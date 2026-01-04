import mysql.connector
from mysql.connector import Error
from flask import Flask, render_template, request, redirect, url_for, g, session, flash
from datetime import date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps # We need this for our decorator

app = Flask(__name__)

app.config['SECRET_KEY'] = 'str' 
DB_HOST = '127.0.0.1'
DB_USER = 'root'
DB_PASS = 'PK289'
DB_NAME = 'vehicle_rental'

def get_db():
    if 'db' not in g:
        try:
            g.db = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASS,
                database=DB_NAME
            )
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def execute_query(query, args=(), fetch_one=False, fetch_all=False, commit=False):
    db = get_db()
    if db is None:
        flash("Database connection failed. Please check credentials in app.py.", "error")
        return "Database connection failed."
    
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(query, args)
        if commit:
            db.commit()
            last_row_id = cursor.lastrowid
            cursor.close()
            return last_row_id
        elif fetch_one:
            result = cursor.fetchone()
            cursor.close()
            return result
        elif fetch_all:
            result = cursor.fetchall()
            cursor.close()
            return result
    except Error as e:
        print(f"Error executing query: {e}")
        db.rollback()
        cursor.close()
        flash(f"Database error: {e}", "error")
        return f"Database error: {e}"
    
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'customer_id' not in session:
            flash("You must be logged in to view this page.", "error")
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            flash("You do not have permission to access this page.", "error")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register a new user."""
    if request.method == 'POST':
        data = {
            'first_name': request.form['first_name'],
            'last_name': request.form['last_name'],
            'email': request.form['email'],
            'address': request.form['address'],
            'license_number': request.form['license_number'],
            'password': request.form['password']
        }
        
        user = execute_query("SELECT * FROM customer WHERE Email = %s", (data['email'],), fetch_one=True)
        if user:
            flash("Email already registered.", "error")
            return render_template('register.html')

        password_hash = generate_password_hash(data['password'])

        query = """
        INSERT INTO customer (FirstName, LastName, Email, Address, LicenseNumber, PasswordHash, is_admin)
        VALUES (%s, %s, %s, %s, %s, %s, 0)
        """
        args = (data['first_name'], data['last_name'], data['email'], data['address'], data['license_number'], password_hash)
        
        result = execute_query(query, args, commit=True)

        if isinstance(result, str):
            return render_template('register.html')
        else:
            session['customer_id'] = result
            session['first_name'] = data['first_name']
            session['is_admin'] = False
            flash("Account created successfully! You are now logged in.", "success")
            return redirect(url_for('view_vehicles'))
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Log a user in."""
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = execute_query("SELECT * FROM customer WHERE Email = %s", (email,), fetch_one=True)
        
        if isinstance(user, str):
            return render_template('login.html')

        if user and check_password_hash(user['PasswordHash'], password):
            session.clear()
            session['customer_id'] = user['CustomerID']
            session['first_name'] = user['FirstName']
            session['is_admin'] = user['is_admin']
            flash(f"Welcome back, {session['first_name']}!", "success")
            return redirect(url_for('view_vehicles'))
        else:
            flash("Invalid email or password.", "error")
            return render_template('login.html')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Log a user out."""
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for('index'))

@app.route('/')
def index():
    """Home page route"""
    return render_template('index.html')

@app.route('/vehicles')
def view_vehicles():
    """Page to display all available vehicles"""
    query = """
    SELECT v.LicensePlate, v.Make, v.Model, v.Year, v.DailyRate, v.image_url,
           vt.TypeName, l.City, l.State, l.Address
    FROM vehicle v
    JOIN vehicle_type vt ON v.TypeID = vt.TypeID
    JOIN location l ON v.CurrentLocationID = l.LocationID
    WHERE v.is_available = 1
    ORDER BY v.Make, v.Model
    """
    vehicles = execute_query(query, fetch_all=True)
    
    if isinstance(vehicles, str):
        return render_template('vehicles.html', error=vehicles, vehicles=[])
        
    return render_template('vehicles.html', vehicles=vehicles)

@app.route('/rentals')
@login_required
def view_rentals():
    """Show active rentals AND vehicles listed by the user."""

    rental_query = """
    SELECT r.RentalID, r.PickupDate, r.ExpectedReturnDate, r.TotalCost,
           c.FirstName, c.LastName,
           v.Make, v.Model, v.LicensePlate
    FROM rental r
    JOIN customer c ON r.CustomerID = c.CustomerID
    JOIN vehicle v ON r.LicensePlate = v.LicensePlate
    WHERE r.ActualReturnDate IS NULL
    AND c.CustomerID = %s
    ORDER BY r.ExpectedReturnDate ASC
    """
    my_rentals = execute_query(rental_query, (session['customer_id'],), fetch_all=True)

    listing_query = """
    SELECT v.LicensePlate, v.Make, v.Model, v.DailyRate, v.is_available,
           v.image_url,
           r.ExpectedReturnDate AS RentedUntil
    FROM vehicle v
    LEFT JOIN rental r ON v.LicensePlate = r.LicensePlate AND r.ActualReturnDate IS NULL
    WHERE v.OwnerID = %s
    ORDER BY v.Make
    """
    my_listings = execute_query(listing_query, (session['customer_id'],), fetch_all=True)
    
    if isinstance(my_rentals, str): my_rentals = []
    if isinstance(my_listings, str): my_listings = []
    
    return render_template('rentals.html', rentals=my_rentals, listings=my_listings)

@app.route('/rent', methods=['POST'])
@login_required 
def rent_vehicle():
    """Handle the vehicle renting logic."""
    license_plate = request.form['license_plate']
    customer_id = session['customer_id']
    
    if not license_plate:
        flash("Invalid request.", "error")
        return redirect(url_for('view_vehicles'))

    vehicle = execute_query("SELECT * FROM vehicle WHERE LicensePlate = %s AND is_available = 1", (license_plate,), fetch_one=True)
    if isinstance(vehicle, str) or not vehicle:
        flash("Error: Vehicle not available or database error.", "error")
        return redirect(url_for('view_vehicles'))

    today = date.today()
    return_date = today + timedelta(days=7)
    total_cost = vehicle['DailyRate'] * 7
    pickup_location = vehicle['CurrentLocationID']
    dropoff_location = pickup_location 

    insert_query = """
    INSERT INTO rental (PickupDate, ExpectedReturnDate, TotalCost, CustomerID, LicensePlate, DropoffLocationID)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    args = (today, return_date, total_cost, customer_id, license_plate, dropoff_location)
    rental_result = execute_query(insert_query, args, commit=True)
    
    if isinstance(rental_result, str):
        return redirect(url_for('view_vehicles'))

    update_query = "UPDATE vehicle SET is_available = 0 WHERE LicensePlate = %s"
    update_result = execute_query(update_query, (license_plate,), commit=True)
    
    if isinstance(update_result, str):
        return redirect(url_for('view_vehicles'))

    flash("Vehicle rented successfully! View your active rentals.", "success")
    return redirect(url_for('view_rentals'))

@app.route('/add_vehicle', methods=['GET', 'POST'])
@login_required 
def add_vehicle():
    """Page to add a new vehicle."""
    types = execute_query("SELECT * FROM vehicle_type ORDER BY TypeName", fetch_all=True)

    if isinstance(types, str):
         flash("Could not load vehicle types.", "error")
         return render_template('add_vehicle.html', vehicle_types=[], locations=[])

    if request.method == 'POST':

        loc_address = request.form['location_address']
        loc_city = request.form['location_city']
        loc_state = request.form['location_state']
        
        location_id = None
        
        existing_loc_query = "SELECT LocationID FROM location WHERE Address = %s AND City = %s AND State = %s"
        existing_loc = execute_query(existing_loc_query, (loc_address, loc_city, loc_state), fetch_one=True)
        
        if existing_loc:
            location_id = existing_loc['LocationID']
        else:
            insert_loc_query = "INSERT INTO location (Address, City, State) VALUES (%s, %s, %s)"
            location_id = execute_query(insert_loc_query, (loc_address, loc_city, loc_state), commit=True)
            
            if isinstance(location_id, str):
                flash("Could not create new location.", "error")
                return render_template('add_vehicle.html', vehicle_types=types)

        data = {
            'license_plate': request.form['license_plate'],
            'make': request.form['make'],
            'model': request.form['model'],
            'year': request.form['year'],
            'daily_rate': request.form['daily_rate'],
            'type_id': request.form['type_id'],
            'location_id': location_id,     
            'image_url': request.form.get('image_url') or None,
            'owner_id': session['customer_id'] 
        }

        query = """
        INSERT INTO vehicle (LicensePlate, Make, Model, Year, DailyRate, TypeID, CurrentLocationID, image_url, is_available, OwnerID)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 1, %s)
        """
        args = (data['license_plate'], data['make'], data['model'], data['year'],
                data['daily_rate'], data['type_id'], data['location_id'], 
                data['image_url'], data['owner_id'])
        
        result = execute_query(query, args, commit=True)

        if isinstance(result, str):
             flash(result, "error")
             return render_template('add_vehicle.html', vehicle_types=types)
        else:
            flash("Vehicle added successfully!", "success")
            return redirect(url_for('view_vehicles'))

    return render_template('add_vehicle.html', vehicle_types=types)

@app.route('/return_vehicle/<int:rental_id>', methods=['POST'])
@login_required
def return_vehicle(rental_id):
    """Handle returning a vehicle."""
    check_query = """
    SELECT * FROM rental 
    WHERE RentalID = %s AND CustomerID = %s AND ActualReturnDate IS NULL
    """
    rental = execute_query(check_query, (rental_id, session['customer_id']), fetch_one=True)

    if not rental:
        flash("Invalid rental or already returned.", "error")
        return redirect(url_for('view_rentals'))

    today = date.today()
    update_rental_query = "UPDATE rental SET ActualReturnDate = %s WHERE RentalID = %s"
    execute_query(update_rental_query, (today, rental_id), commit=True)

    license_plate = rental['LicensePlate']
    update_vehicle_query = "UPDATE vehicle SET is_available = 1 WHERE LicensePlate = %s"
    execute_query(update_vehicle_query, (license_plate,), commit=True)

    flash("Vehicle returned successfully!", "success")
    return redirect(url_for('view_rentals'))

@app.route('/remove_vehicle/<license_plate>', methods=['POST'])
@login_required
def remove_vehicle(license_plate):
    """Allow owner to remove a vehicle (if no active rentals)."""
    
    check_query = "SELECT * FROM vehicle WHERE LicensePlate = %s AND OwnerID = %s"
    vehicle = execute_query(check_query, (license_plate, session['customer_id']), fetch_one=True)
    
    if not vehicle:
        flash("Vehicle not found or you don't have permission.", "error")
        return redirect(url_for('view_rentals'))

    active_rental_query = """
    SELECT * FROM rental 
    WHERE LicensePlate = %s AND ActualReturnDate IS NULL
    """
    active_rental = execute_query(active_rental_query, (license_plate,), fetch_one=True)

    if active_rental:
        flash("Cannot remove vehicle: It is currently rented out.", "error")
        return redirect(url_for('view_rentals'))
    
    delete_query = "DELETE FROM vehicle WHERE LicensePlate = %s"
    result = execute_query(delete_query, (license_plate,), commit=True)
    
    if isinstance(result, str):
        if "foreign key constraint" in result.lower():
            flash("Cannot delete: This vehicle has past rental records.", "error")
        else:
            flash(f"Error removing vehicle: {result}", "error")
    else:
        flash("Vehicle removed successfully.", "success")
        
    return redirect(url_for('view_rentals'))

@app.route('/customers')
@login_required 
@admin_required
def view_customers():
    """Show all customers."""
    customers = execute_query("SELECT * FROM customer ORDER BY LastName, FirstName", fetch_all=True)
    if isinstance(customers, str):
        return render_template('customers.html', error=customers, customers=[])
    return render_template('customers.html', customers=customers)


if __name__ == '__main__':
    app.run(debug=True)