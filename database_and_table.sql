CREATE DATABASE IF NOT EXISTS greenmove_vrms;
USE greenmove_vrms;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    date_of_birth DATE NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NOT NULL,
    postcode VARCHAR(10) NOT NULL,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    account_status ENUM('active', 'suspended', 'inactive') DEFAULT 'active',
    email_verified BOOLEAN DEFAULT FALSE,
    phone_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_phone (phone),
    INDEX idx_account_status (account_status)
);

CREATE TABLE driving_licenses (
    license_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    license_number VARCHAR(50) UNIQUE NOT NULL,
    license_type VARCHAR(20) NOT NULL,
    issue_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    issuing_state VARCHAR(50) NOT NULL,
    verification_status ENUM('pending', 'verified', 'rejected') DEFAULT 'pending',
    document_path VARCHAR(255),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    verified_at TIMESTAMP NULL,
    verified_by VARCHAR(100),
    rejection_reason TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    INDEX idx_customer_id (customer_id),
    INDEX idx_license_number (license_number),
    INDEX idx_verification_status (verification_status)
);

CREATE TABLE user_sessions (
    session_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    logout_time TIMESTAMP NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    INDEX idx_customer_id (customer_id),
    INDEX idx_session_token (session_token),
    INDEX idx_is_active (is_active)
);

CREATE TABLE password_resets (
    reset_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    reset_token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    used_at TIMESTAMP NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    INDEX idx_reset_token (reset_token),
    INDEX idx_customer_id (customer_id)
);

CREATE TABLE audit_logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT,
    action_type VARCHAR(100) NOT NULL,
    action_description TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL,
    INDEX idx_customer_id (customer_id),
    INDEX idx_action_type (action_type),
    INDEX idx_created_at (created_at)
);

INSERT INTO customers (
    first_name, 
    last_name, 
    email, 
    phone, 
    password_hash, 
    date_of_birth, 
    address, 
    city, 
    state, 
    postcode,
    email_verified
) VALUES 
(
    'John', 
    'Smith', 
    'john.smith@example.com', 
    '0412345678', 
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5lXg.YvMmKPoi',
    '1990-05-15', 
    '123 Collins Street', 
    'Melbourne', 
    'VIC', 
    '3000',
    TRUE
),
(
    'Sarah', 
    'Johnson', 
    'sarah.johnson@example.com', 
    '0423456789', 
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5lXg.YvMmKPoi',
    '1985-08-22', 
    '456 Swanston Street', 
    'Melbourne', 
    'VIC', 
    '3000',
    TRUE
),
(
    'Michael', 
    'Brown', 
    'michael.brown@example.com', 
    '0434567890', 
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5lXg.YvMmKPoi',
    '1992-12-10', 
    '789 Bourke Street', 
    'Melbourne', 
    'VIC', 
    '3001',
    TRUE
);

INSERT INTO driving_licenses (
    customer_id,
    license_number,
    license_type,
    issue_date,
    expiry_date,
    issuing_state,
    verification_status
) VALUES
(1, 'VIC123456789', 'Full', '2020-01-15', '2030-01-15', 'VIC', 'verified'),
(2, 'VIC987654321', 'Full', '2019-06-20', '2029-06-20', 'VIC', 'verified'),
(3, 'VIC456789123', 'Full', '2021-03-10', '2031-03-10', 'VIC', 'pending');

SHOW TABLES;

SELECT COUNT(*) as total_customers FROM customers;

SELECT 
    customer_id,
    CONCAT(first_name, ' ', last_name) AS full_name,
    email,
    phone,
    city,
    state,
    account_status
FROM customers;

SELECT 
    dl.license_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    dl.license_number,
    dl.license_type,
    dl.expiry_date,
    dl.verification_status
FROM driving_licenses dl
JOIN customers c ON dl.customer_id = c.customer_id;





