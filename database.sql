CREATE DATABASE IF NOT EXISTS vehicle_rental;
USE vehicle_rental;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS rental;
DROP TABLE IF EXISTS vehicle;
DROP TABLE IF EXISTS location;
DROP TABLE IF EXISTS vehicle_type;
DROP TABLE IF EXISTS customer;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE customer (
    CustomerID INT AUTO_INCREMENT PRIMARY KEY,
    FirstName VARCHAR(100) NOT NULL,
    LastName VARCHAR(100) NOT NULL,
    Email VARCHAR(255) UNIQUE NOT NULL,
    Address VARCHAR(512) NOT NULL,
    LicenseNumber VARCHAR(100) UNIQUE NOT NULL,
    PasswordHash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE location (
    LocationID INT AUTO_INCREMENT PRIMARY KEY,
    Address VARCHAR(512) NOT NULL,
    City VARCHAR(100) NOT NULL,
    State VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE vehicle_type (
    TypeID INT AUTO_INCREMENT PRIMARY KEY,
    TypeName VARCHAR(100) NOT NULL,
    Description TEXT NULL
);

CREATE TABLE vehicle (
    LicensePlate VARCHAR(20) PRIMARY KEY,
    Make VARCHAR(100) NOT NULL,
    Model VARCHAR(100) NOT NULL,
    Year INT NOT NULL,
    DailyRate DECIMAL(10, 2) NOT NULL,
    TypeID INT NOT NULL,
    CurrentLocationID INT NOT NULL,
    OwnerID INT NOT NULL,
    is_available BOOLEAN DEFAULT 1,
    image_url VARCHAR(1024) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (TypeID) REFERENCES vehicle_type(TypeID),
    FOREIGN KEY (CurrentLocationID) REFERENCES location(LocationID),
    FOREIGN KEY (OwnerID) REFERENCES customer(CustomerID)
);

CREATE TABLE rental (
    RentalID INT AUTO_INCREMENT PRIMARY KEY,
    PickupDate DATE NOT NULL,
    ExpectedReturnDate DATE NOT NULL,
    ActualReturnDate DATE NULL,
    TotalCost DECIMAL(10, 2) NOT NULL,
    CustomerID INT NOT NULL,
    LicensePlate VARCHAR(20) NOT NULL,
    DropoffLocationID INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (CustomerID) REFERENCES customer(CustomerID),
    FOREIGN KEY (LicensePlate) REFERENCES vehicle(LicensePlate),
    FOREIGN KEY (DropoffLocationID) REFERENCES location(LocationID)
);

INSERT INTO vehicle_type (TypeName, Description) VALUES
('Sedan', 'A standard 4-door car.'),
('SUV', 'Sport Utility Vehicle, great for families.'),
('Sport Bike', 'A high-performance motorcycle.'),
('Cruiser Bike', 'A comfortable motorcycle for long rides.'),
('Scooter', 'Easy-to-ride scooter for city travel.');

INSERT INTO location(LocationID, Address, City, State) VALUES
(1,'Ravi Nagar','Nanded','Maharashtra'),
(2,'Kondhwa','Pune','Maharashtra'),
(3,'Lonavala','Mumbai','Maharashtra');

INSERT INTO customer (FirstName, LastName, Email, Address, LicenseNumber, PasswordHash, is_admin) VALUES
('Admin', 'User', 'admin@example.com', 'Admin HQ', 'ADM-001', 'placeholder_hash', 1),
('Pranav', 'Student', 'pranav@vit.edu', 'VIT Pune', 'MH-12-001', 'placeholder_hash', 0);

INSERT INTO vehicle (LicensePlate, Make, Model, Year, DailyRate, TypeID, CurrentLocationID, OwnerID, image_url) VALUES
('ABC-123', 'Toyota', 'Camry', 2022, 50.00, 1, 1, 1, 'https://www.topgear.com/sites/default/files/2024/06/2025_Camry_XLE_AWD_OceanGem_100_1.jpg?w=1784&h=1004'),
('DEF-456', 'Ford', 'Explorer', 2023, 75.00, 2, 2, 1, 'https://rpmweb.ca/imager/medias/8886847/Ford_Explorer_ST_2025_01_550ccdc016b66ec25cd6ec310268ae53.jpg'),
('GHI-789', 'Yamaha', 'R1', 2022, 90.00, 3, 1, 2, 'https://superbikefactory.co.uk/media/magefan_blog/Yamaha_R1_1.png'),
('JKL-012', 'Vespa', 'Primavera', 2023, 35.00, 5, 3, 2, 'https://images.piaggio.com/vespa/vehicles/evpr000ep1/evprd13ep1/evprd13ep1-01.png');

INSERT INTO rental (PickupDate, ExpectedReturnDate, TotalCost, CustomerID, LicensePlate, DropoffLocationID) VALUES
(CURDATE() - INTERVAL 3 DAY, CURDATE() + INTERVAL 4 DAY, 560.00, 2, 'DEF-456', 2);

UPDATE vehicle SET is_available = 0 WHERE LicensePlate = 'DEF-456';

FLUSH PRIVILEGES;