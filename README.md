# Vehicle Rental System 🚗💨

A full-stack DBMS project built with **Python Flask** and **MySQL**. This application allows users to rent vehicles (cars, bikes, scooters) and also list their own vehicles for others to rent (Peer-to-Peer model). It features a responsive UI with Dark Mode support and secure authentication.

## 📋 Features

### User Features
* **User Authentication:** Secure Registration and Login using password hashing.
* **Browse Vehicles:** View available vehicles with images, pricing, and specific types (Sedan, SUV, Bike, etc.).
* **Rent a Vehicle:** Book a vehicle for a week (automatic availability updates in the database).
* **Active Rentals Dashboard:** View currently rented vehicles and calculated costs.
* **Return Vehicle:** Return a rented vehicle to make it available again for others.

### Peer-to-Peer Features (Owner Mode)
* **List Your Vehicle:** Users can upload/add their own vehicles to the platform.
* **Manage Listings:** View status of owned vehicles (Available vs. Rented Out).
* **Remove Vehicle:** Owners can remove their vehicle listings (protected by database constraints ensuring no active rentals exist).

### Technical Features
* **Database Integrity:** Uses Foreign Keys to link Customers, Rentals, and Vehicles.
* **Dynamic Locations:** Automatically handles new pickup locations during vehicle addition.
* **Responsive UI:** Works on mobile and desktop.
* **Dark Mode:** Toggle between Light and Dark themes (persists via LocalStorage).

---

## 🛠️ Tech Stack

* **Frontend:** HTML5, CSS3 (Custom Variables), JavaScript (Vanilla).
* **Backend:** Python 3, Flask Microframework.
* **Database:** MySQL (Relational Schema).
* **Libraries:** `mysql-connector-python`, `werkzeug` (security).

---

## ⚙️ Installation & Setup

### 1. Prerequisites
* Python 3.x installed.
* MySQL Server installed and running.

### 2. Install Dependencies
Open your terminal/command prompt in the project directory and run:

```bash
pip install flask mysql-connector-python werkzeug