-- GreenMove Vehicle Rental Database
-- Create the database
CREATE DATABASE IF NOT EXISTS greenmove_rentals;
USE greenmove_rentals;

-- Drop existing tables if they exist
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS categories;

-- ============================================
-- Categories Table
-- ============================================
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    daily_rate DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================
-- Vehicles Table
-- ============================================
CREATE TABLE vehicles (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    make VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    year INT NOT NULL,
    color VARCHAR(30) NOT NULL,
    license_plate VARCHAR(20) UNIQUE NOT NULL,
    vin VARCHAR(50) UNIQUE NOT NULL,
    fuel_type ENUM('electric', 'hybrid', 'petrol', 'diesel') NOT NULL,
    transmission_type ENUM('automatic', 'manual') NOT NULL,
    seating_capacity INT NOT NULL,
    current_mileage INT DEFAULT 0,
    location VARCHAR(100) NOT NULL,
    daily_rate DECIMAL(10, 2) NOT NULL,
    vehicle_status ENUM('available', 'rented', 'maintenance', 'retired') DEFAULT 'available',
    features TEXT,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT,
    INDEX idx_status (vehicle_status),
    INDEX idx_fuel_type (fuel_type),
    INDEX idx_category (category_id),
    INDEX idx_location (location)
);

-- ============================================
-- Bookings Table
-- (Links to your existing customer database via customer_id)
-- ============================================
CREATE TABLE bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,  -- References your customer database
    vehicle_id INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    pickup_location VARCHAR(100) NOT NULL,
    dropoff_location VARCHAR(100) NOT NULL,
    total_days INT NOT NULL,
    daily_rate DECIMAL(10, 2) NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    booking_status ENUM('pending', 'confirmed', 'active', 'completed', 'cancelled') DEFAULT 'pending',
    payment_status ENUM('pending', 'paid', 'refunded') DEFAULT 'pending',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE RESTRICT,
    INDEX idx_customer (customer_id),
    INDEX idx_vehicle (vehicle_id),
    INDEX idx_dates (start_date, end_date),
    INDEX idx_status (booking_status)
);

-- ============================================
-- Insert Sample Categories
-- ============================================
INSERT INTO categories (category_name, description, daily_rate) VALUES
('Compact Electric', 'Small electric vehicles perfect for city driving', 45.00),
('Sedan Electric', 'Comfortable electric sedans for longer trips', 65.00),
('SUV Electric', 'Spacious electric SUVs for families', 95.00),
('Luxury Electric', 'Premium electric vehicles with advanced features', 150.00),
('Hybrid Sedan', 'Fuel-efficient hybrid sedans', 55.00),
('Hybrid SUV', 'Eco-friendly hybrid SUVs', 80.00),
('Economy Petrol', 'Budget-friendly petrol vehicles', 35.00),
('Standard Petrol', 'Standard petrol vehicles for everyday use', 50.00);

-- ============================================
-- Insert Sample Vehicles with Image URLs
-- ============================================

-- Electric Vehicles
INSERT INTO vehicles (category_id, make, model, year, color, license_plate, vin, fuel_type, transmission_type, seating_capacity, current_mileage, location, daily_rate, vehicle_status, features, image_url) VALUES
(2, 'Tesla', 'Model 3', 2023, 'Pearl White', 'EV-001-VIC', '5YJ3E1EA1KF123456', 'electric', 'automatic', 5, 5230, 'Melbourne CBD', 65.00, 'available', 'Autopilot, Premium Audio, Glass Roof', 'https://images.unsplash.com/photo-1560958089-b8a1929cea89?w=800'),

(1, 'Nissan', 'Leaf', 2022, 'Blue', 'EV-002-VIC', '1N4AZ1CP1KC987654', 'electric', 'automatic', 5, 12450, 'South Melbourne', 45.00, 'available', 'ProPILOT Assist, Apple CarPlay, Heated Seats', 'https://images.unsplash.com/photo-1593941707882-a5bba14938c7?w=800'),

(3, 'Tesla', 'Model Y', 2023, 'Midnight Silver', 'EV-003-VIC', '7SAYGDEE1NF456789', 'electric', 'automatic', 7, 8920, 'Richmond', 95.00, 'available', 'Full Self-Driving, Panoramic Roof, Premium Interior', 'https://images.unsplash.com/photo-1617788138017-80ad40651399?w=800'),

(4, 'Porsche', 'Taycan', 2023, 'Frozen Blue', 'EV-004-VIC', 'WP0AD2A77KS123789', 'electric', 'automatic', 4, 3450, 'Brighton', 150.00, 'available', 'Sport Chrono, Adaptive Air Suspension, Premium Sound', 'https://images.unsplash.com/photo-1614200187524-dc4b892acf16?w=800'),

(2, 'Hyundai', 'Ioniq 5', 2023, 'Cyber Grey', 'EV-005-VIC', 'KMHH381BBNU123456', 'electric', 'automatic', 5, 6780, 'Carlton', 65.00, 'available', 'Vehicle-to-Load, Digital Mirrors, Solar Roof', 'https://images.unsplash.com/photo-1633103863565-464c935d5b3d?w=800'),

(1, 'Chevrolet', 'Bolt EV', 2022, 'Bright Blue', 'EV-006-VIC', '1G1FW6S00L4123456', 'electric', 'automatic', 5, 15230, 'Fitzroy', 45.00, 'rented', 'DC Fast Charging, Rearview Camera, WiFi Hotspot', 'https://images.unsplash.com/photo-1593941707874-ef25b8b4a92b?w=800'),

(2, 'BMW', 'i4', 2023, 'Sophisto Grey', 'EV-007-VIC', 'WBA8E1C09NCG12345', 'electric', 'automatic', 5, 4120, 'South Yarra', 65.00, 'available', 'Curved Display, Harman Kardon, Adaptive M Suspension', 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQB4MyJ9IDFfimBH1HgWvba9JYq4LE1DBycKw&s'),
-
-- Hybrid Vehicles
(5, 'Toyota', 'Prius', 2023, 'Silver', 'HY-001-VIC', 'JTDKARFU1N3123456', 'hybrid', 'automatic', 5, 8450, 'Melbourne CBD', 55.00, 'available', 'Hybrid Synergy Drive, Smart Entry, LED Lights', 'https://images.unsplash.com/photo-1600176257414-af1ab44b0326?w=800'),

(6, 'Toyota', 'RAV4 Hybrid', 2023, 'Magnetic Grey', 'HY-002-VIC', '2T3F1RFV8LW123456', 'hybrid', 'automatic', 5, 9870, 'Docklands', 80.00, 'available', 'All-Wheel Drive, Power Liftgate, Wireless Charging', 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=800'),

(5, 'Honda', 'Accord Hybrid', 2022, 'Platinum White', 'HY-003-VIC', '1HGCV1F47NA123456', 'hybrid', 'automatic', 5, 11230, 'St Kilda', 55.00, 'available', 'Honda Sensing, Leather Seats, Sunroof', 'https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?w=800'),

(6, 'Lexus', 'RX 450h', 2023, 'Atomic Silver', 'HY-004-VIC', 'JTJBZMCA6N2123456', 'hybrid', 'automatic', 5, 5430, 'Toorak', 80.00, 'maintenance', 'Mark Levinson Audio, Head-Up Display, Adaptive Cruise', 'https://images.unsplash.com/photo-1617814076367-b759c7d7e738?w=800'),

(5, 'Kia', 'Niro Hybrid', 2023, 'Aurora Black', 'HY-005-VIC', 'KNDCB3LC1N5123456', 'hybrid', 'automatic', 5, 7890, 'Hawthorn', 55.00, 'available', 'Smart Cruise Control, Lane Keep Assist, Wireless Charging', 'https://images.unsplash.com/photo-1616422285623-13ff0162193c?w=800'),

-- Petrol Vehicles
(7, 'Toyota', 'Corolla', 2022, 'White', 'PT-001-VIC', '2T1BURHE5NC123456', 'petrol', 'automatic', 5, 18900, 'Footscray', 35.00, 'available', 'Reversing Camera, Bluetooth, Air Conditioning', 'https://images.unsplash.com/photo-1623869675781-80aa31baa6db?w=800'),

(8, 'Honda', 'Civic', 2023, 'Rallye Red', 'PT-002-VIC', '2HGFE1F50NH123456', 'petrol', 'automatic', 5, 7650, 'Preston', 50.00, 'available', 'Lane Keep Assist, Adaptive Cruise, Apple CarPlay', 'https://images.unsplash.com/photo-1590362891991-f776e747a588?w=800'),

(8, 'Mazda', 'Mazda3', 2023, 'Soul Red', 'PT-003-VIC', 'JM1BPBCM3N1123456', 'petrol', 'automatic', 5, 6230, 'Box Hill', 50.00, 'available', 'i-Activsense Safety, Bose Audio, Leather Interior', 'https://images.unsplash.com/photo-1617531653332-bd46c24f2068?w=800'),

(7, 'Kia', 'Rio', 2022, 'Aurora Black', 'PT-004-VIC', 'KNADH4A38N6123456', 'petrol', 'manual', 5, 22340, 'Dandenong', 35.00, 'available', 'Rear Parking Sensors, 7-inch Display, Cruise Control', 'https://images.unsplash.com/photo-1610736099803-be3fc97c52ca?w=800'),

(8, 'Hyundai', 'Elantra', 2023, 'Intense Blue', 'PT-005-VIC', '5NPD84LF3NH123456', 'petrol', 'automatic', 5, 5670, 'Essendon', 50.00, 'available', 'SmartSense Suite, Digital Cluster, Sunroof', 'https://images.unsplash.com/photo-1619682817481-e994891cd1f5?w=800'),

-- Diesel Vehicles
(8, 'Volkswagen', 'Golf TDI', 2022, 'Deep Black', 'DS-001-VIC', '3VW217AU1NM123456', 'diesel', 'automatic', 5, 14560, 'Geelong', 50.00, 'available', 'Digital Cockpit, Adaptive Cruise, Parking Assist', 'https://images.unsplash.com/photo-1622353219448-46a009f0d44f?w=800'),

(8, 'Audi', 'Q5 TDI', 2023, 'Navarra Blue', 'DS-002-VIC', 'WA1B2AFY7N2123456', 'diesel', 'automatic', 5, 8920, 'Camberwell', 50.00, 'available', 'Quattro AWD, Virtual Cockpit, Matrix LED', 'https://images.unsplash.com/photo-1606016159991-8761e4f97aef?w=800');

-- ============================================
-- Sample Bookings (using fictional customer_ids)
-- You would replace these with actual customer_ids from your customer database
-- ============================================
INSERT INTO bookings (customer_id, vehicle_id, start_date, end_date, pickup_location, dropoff_location, total_days, daily_rate, total_amount, booking_status, payment_status, notes) VALUES
(1, 1, '2026-01-25', '2026-01-28', 'Melbourne CBD', 'Melbourne CBD', 3, 65.00, 195.00, 'confirmed', 'paid', 'Customer requested Tesla Model 3'),
(2, 8, '2026-01-24', '2026-01-31', 'Melbourne CBD', 'Melbourne CBD', 7, 55.00, 385.00, 'active', 'paid', 'Weekly rental for business trip'),
(3, 13, '2026-02-01', '2026-02-05', 'Footscray', 'Footscray', 4, 35.00, 140.00, 'pending', 'pending', 'First time customer'),
(1, 6, '2026-01-20', '2026-01-23', 'Fitzroy', 'Fitzroy', 3, 45.00, 135.00, 'completed', 'paid', 'Returned on time');

-- ============================================
-- Create Useful Views
-- ============================================

-- View: Available Vehicles with Category Info
CREATE OR REPLACE VIEW v_available_vehicles AS
SELECT 
    v.vehicle_id,
    v.make,
    v.model,
    v.year,
    v.color,
    v.license_plate,
    v.fuel_type,
    v.transmission_type,
    v.seating_capacity,
    v.current_mileage,
    v.location,
    v.daily_rate,
    v.vehicle_status,
    v.features,
    v.image_url,
    c.category_id,
    c.category_name,
    c.description as category_description
FROM vehicles v
INNER JOIN categories c ON v.category_id = c.category_id
WHERE v.vehicle_status = 'available'
ORDER BY v.created_at DESC;

-- View: All Vehicles with Category Info
CREATE OR REPLACE VIEW v_all_vehicles AS
SELECT 
    v.*,
    c.category_name,
    c.description as category_description
FROM vehicles v
INNER JOIN categories c ON v.category_id = c.category_id
ORDER BY v.vehicle_status, v.make, v.model;

-- View: Booking Summary
CREATE OR REPLACE VIEW v_booking_summary AS
SELECT 
    b.booking_id,
    b.customer_id,
    b.start_date,
    b.end_date,
    b.total_days,
    b.total_amount,
    b.booking_status,
    b.payment_status,
    v.make,
    v.model,
    v.year,
    v.license_plate,
    v.fuel_type,
    v.image_url
FROM bookings b
INNER JOIN vehicles v ON b.vehicle_id = v.vehicle_id
ORDER BY b.created_at DESC;

-- ============================================
-- Stored Procedures for Common Operations
-- ============================================

DELIMITER //

-- Procedure: Get Available Vehicles by Filters
CREATE PROCEDURE sp_get_filtered_vehicles(
    IN p_fuel_type VARCHAR(20),
    IN p_category_id INT,
    IN p_status VARCHAR(20)
)
BEGIN
    SELECT * FROM v_all_vehicles
    WHERE 
        (p_fuel_type IS NULL OR fuel_type = p_fuel_type)
        AND (p_category_id IS NULL OR category_id = p_category_id)
        AND (p_status IS NULL OR vehicle_status = p_status)
    ORDER BY daily_rate;
END //

-- Procedure: Check Vehicle Availability for Date Range
CREATE PROCEDURE sp_check_availability(
    IN p_vehicle_id INT,
    IN p_start_date DATE,
    IN p_end_date DATE
)
BEGIN
    SELECT 
        v.vehicle_id,
        v.make,
        v.model,
        v.vehicle_status,
        CASE 
            WHEN v.vehicle_status != 'available' THEN FALSE
            WHEN EXISTS (
                SELECT 1 FROM bookings 
                WHERE vehicle_id = p_vehicle_id 
                AND booking_status IN ('confirmed', 'active')
                AND (
                    (start_date <= p_start_date AND end_date >= p_start_date)
                    OR (start_date <= p_end_date AND end_date >= p_end_date)
                    OR (start_date >= p_start_date AND end_date <= p_end_date)
                )
            ) THEN FALSE
            ELSE TRUE
        END as is_available
    FROM vehicles v
    WHERE v.vehicle_id = p_vehicle_id;
END //

DELIMITER ;

-- ============================================
-- Sample Queries for Common Operations
-- ============================================

-- Query 1: Get all available electric vehicles
-- SELECT * FROM v_available_vehicles WHERE fuel_type = 'electric';

-- Query 2: Get vehicles by category
-- SELECT * FROM v_available_vehicles WHERE category_id = 2;

-- Query 3: Get all bookings for a specific customer
-- SELECT * FROM v_booking_summary WHERE customer_id = 1;

-- Query 4: Get vehicles available in a specific location
-- SELECT * FROM v_available_vehicles WHERE location LIKE '%Melbourne CBD%';

-- Query 5: Calculate revenue for a date range
-- SELECT 
--     SUM(total_amount) as total_revenue,
--     COUNT(*) as total_bookings,
--     AVG(total_amount) as average_booking_value
-- FROM bookings
-- WHERE booking_status = 'completed'
-- AND start_date >= '2026-01-01'
-- AND end_date <= '2026-01-31';