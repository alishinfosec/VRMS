# app.py - Enhanced GreenMove VRMS Backend (FIXED)
from flask import Flask, request, jsonify, session
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import bcrypt
from datetime import datetime, timedelta
import secrets
import re
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
CORS(app, supports_credentials=True)

# Upload configuration for license documents
UPLOAD_FOLDER = 'uploads/licenses'
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database Configuration - FIXED with auth_plugin
DB_CONFIG_CUSTOMERS = {
    'host': 'localhost',
    'user': 'root',
    'password': 'heroalish69',  # ⚠️ CHANGE THIS!
    'database': 'greenmove_vrms',
    'port': 3306,
    'auth_plugin': 'mysql_native_password'  # FIX: Add this line
}

DB_CONFIG_VEHICLES = {
    'host': 'localhost',
    'user': 'root',
    'password': 'heroalish69',  # ⚠️ CHANGE THIS!
    'database': 'greenmove_rentals',
    'port': 3306,
    'auth_plugin': 'mysql_native_password'  # FIX: Add this line
}

# ============================================
# DATABASE CONNECTION FUNCTIONS
# ============================================

def get_db_connection(db_type='customers'):
    """Create and return a database connection"""
    try:
        config = DB_CONFIG_CUSTOMERS if db_type == 'customers' else DB_CONFIG_VEHICLES
        connection = mysql.connector.connect(**config)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error connecting to MySQL ({db_type}): {e}")
        return None

# ============================================
# UTILITY FUNCTIONS
# ============================================

def hash_password(password):
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password, hashed_password):
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate Australian phone number"""
    pattern = r'^04\d{8}$|^(\+61|0061)4\d{8}$'
    return re.match(pattern, phone.replace(' ', '')) is not None

def calculate_age(date_of_birth):
    """Calculate age from date of birth"""
    today = datetime.now().date()
    if isinstance(date_of_birth, str):
        date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
    age = today.year - date_of_birth.year
    if today.month < date_of_birth.month or (today.month == date_of_birth.month and today.day < date_of_birth.day):
        age -= 1
    return age

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def log_audit(customer_id, action_type, description, ip_address):
    """Log user actions to audit table"""
    try:
        connection = get_db_connection('customers')
        if connection:
            cursor = connection.cursor()
            query = """
            INSERT INTO audit_logs (customer_id, action_type, action_description, ip_address)
            VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (customer_id, action_type, description, ip_address))
            connection.commit()
            cursor.close()
            connection.close()
    except Exception as e:
        print(f"Audit log error: {e}")

# ============================================
# AUTHENTICATION ENDPOINTS
# ============================================

@app.route('/')
def home():
    """Home endpoint"""
    return jsonify({
        'message': 'GreenMove VRMS API is running!',
        'version': '2.0',
        'status': 'active',
        'features': [
            'Customer Registration & Authentication',
            'Vehicle Management',
            'Booking & Reservation System',
            'License Verification',
            'Audit Logging'
        ]
    })

@app.route('/api/register', methods=['POST'])
def register():
    """Register a new customer"""
    try:
        data = request.get_json()
        
        # Extract and validate data
        first_name = data.get('firstName', '').strip()
        last_name = data.get('lastName', '').strip()
        email = data.get('email', '').strip().lower()
        phone = data.get('phone', '').strip()
        password = data.get('password', '')
        date_of_birth = data.get('dob', '')
        address = data.get('address', '').strip()
        city = data.get('city', '').strip()
        state = data.get('state', '').strip()
        postcode = data.get('postcode', '').strip()
        
        # Validation
        if not all([first_name, last_name, email, phone, password, date_of_birth, address, city, state, postcode]):
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        if not validate_email(email):
            return jsonify({'success': False, 'message': 'Invalid email format'}), 400
        
        if not validate_phone(phone):
            return jsonify({'success': False, 'message': 'Invalid phone number format (Australian format required)'}), 400
        
        if len(password) < 8:
            return jsonify({'success': False, 'message': 'Password must be at least 8 characters'}), 400
        
        age = calculate_age(date_of_birth)
        if age < 18:
            return jsonify({'success': False, 'message': 'You must be at least 18 years old to register'}), 400
        
        if age > 100:
            return jsonify({'success': False, 'message': 'Invalid date of birth'}), 400
        
        # Hash password
        password_hash = hash_password(password)
        
        # Database operations
        connection = get_db_connection('customers')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Check if email already exists
        cursor.execute("SELECT customer_id FROM customers WHERE email = %s", (email,))
        if cursor.fetchone():
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Email already registered'}), 400
        
        # Check if phone already exists
        cursor.execute("SELECT customer_id FROM customers WHERE phone = %s", (phone,))
        if cursor.fetchone():
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Phone number already registered'}), 400
        
        # Insert new customer
        insert_query = """
        INSERT INTO customers (
            first_name, last_name, email, phone, password_hash,
            date_of_birth, address, city, state, postcode, account_status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'active')
        """
        
        cursor.execute(insert_query, (
            first_name, last_name, email, phone, password_hash,
            date_of_birth, address, city, state, postcode
        ))
        
        connection.commit()
        customer_id = cursor.lastrowid
        
        # Log registration
        log_audit(customer_id, 'REGISTRATION', 'New customer registered', request.remote_addr)
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': 'Registration successful! Please login.',
            'customer_id': customer_id
        }), 201
        
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'success': False, 'message': f'Registration failed: {str(e)}'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """Login a customer"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password required'}), 400
        
        connection = get_db_connection('customers')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Fetch customer
        query = """
        SELECT customer_id, first_name, last_name, email, password_hash, account_status
        FROM customers WHERE email = %s
        """
        cursor.execute(query, (email,))
        customer = cursor.fetchone()
        
        if not customer:
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        if customer['account_status'] != 'active':
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Account is suspended or inactive. Please contact support.'}), 403
        
        if not verify_password(password, customer['password_hash']):
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        # Update last login
        cursor.execute("UPDATE customers SET last_login = NOW() WHERE customer_id = %s", (customer['customer_id'],))
        connection.commit()
        
        # Create session token
        session_token = secrets.token_urlsafe(32)
        
        session_query = """
        INSERT INTO user_sessions (customer_id, session_token, ip_address, user_agent)
        VALUES (%s, %s, %s, %s)
        """
        cursor.execute(session_query, (
            customer['customer_id'], 
            session_token, 
            request.remote_addr, 
            request.headers.get('User-Agent', '')
        ))
        connection.commit()
        
        # Log login
        log_audit(customer['customer_id'], 'LOGIN', 'User logged in successfully', request.remote_addr)
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': 'Login successful!',
            'customer': {
                'customer_id': customer['customer_id'],
                'first_name': customer['first_name'],
                'last_name': customer['last_name'],
                'email': customer['email']
            },
            'session_token': session_token
        }), 200
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'success': False, 'message': 'Login failed'}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    """Logout a customer"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'success': False, 'message': 'No session token provided'}), 401
        
        session_token = auth_header.split(' ')[1]
        
        connection = get_db_connection('customers')
        if connection:
            cursor = connection.cursor()
            
            # Deactivate session
            cursor.execute("""
                UPDATE user_sessions 
                SET is_active = FALSE, logout_time = NOW() 
                WHERE session_token = %s
            """, (session_token,))
            connection.commit()
            
            cursor.close()
            connection.close()
        
        return jsonify({'success': True, 'message': 'Logged out successfully'}), 200
        
    except Exception as e:
        print(f"Logout error: {e}")
        return jsonify({'success': False, 'message': 'Logout failed'}), 500

# ============================================
# CUSTOMER PROFILE ENDPOINTS
# ============================================

@app.route('/api/customer/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    """Get customer profile data"""
    try:
        connection = get_db_connection('customers')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            customer_id, first_name, last_name, email, phone,
            date_of_birth, address, city, state, postcode,
            registration_date, account_status, email_verified, last_login
        FROM customers
        WHERE customer_id = %s
        """
        cursor.execute(query, (customer_id,))
        customer = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not customer:
            return jsonify({'success': False, 'message': 'Customer not found'}), 404
        
        return jsonify({
            'success': True,
            'customer': customer
        }), 200
        
    except Exception as e:
        print(f"Error fetching customer: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch customer data'}), 500

@app.route('/api/customer/<int:customer_id>', methods=['PUT'])
def update_customer(customer_id):
    """Update customer profile"""
    try:
        data = request.get_json()
        
        connection = get_db_connection('customers')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Build update query dynamically
        update_fields = []
        params = []
        
        if 'phone' in data:
            update_fields.append("phone = %s")
            params.append(data['phone'])
        
        if 'address' in data:
            update_fields.append("address = %s")
            params.append(data['address'])
        
        if 'city' in data:
            update_fields.append("city = %s")
            params.append(data['city'])
        
        if 'state' in data:
            update_fields.append("state = %s")
            params.append(data['state'])
        
        if 'postcode' in data:
            update_fields.append("postcode = %s")
            params.append(data['postcode'])
        
        if not update_fields:
            return jsonify({'success': False, 'message': 'No fields to update'}), 400
        
        params.append(customer_id)
        query = f"UPDATE customers SET {', '.join(update_fields)} WHERE customer_id = %s"
        
        cursor.execute(query, params)
        connection.commit()
        
        log_audit(customer_id, 'PROFILE_UPDATE', 'Customer profile updated', request.remote_addr)
        
        cursor.close()
        connection.close()
        
        return jsonify({'success': True, 'message': 'Profile updated successfully'}), 200
        
    except Exception as e:
        print(f"Error updating customer: {e}")
        return jsonify({'success': False, 'message': 'Failed to update profile'}), 500

# ============================================
# DRIVING LICENSE ENDPOINTS
# ============================================

@app.route('/api/license', methods=['POST'])
def upload_license():
    """Upload driving license"""
    try:
        # Check if files are present
        if 'license_document' not in request.files:
            return jsonify({'success': False, 'message': 'No file uploaded'}), 400
        
        file = request.files['license_document']
        
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'message': 'Invalid file type. Only PDF, JPG, JPEG, PNG allowed'}), 400
        
        # Get form data
        customer_id = request.form.get('customer_id')
        license_number = request.form.get('license_number')
        license_type = request.form.get('license_type')
        issue_date = request.form.get('issue_date')
        expiry_date = request.form.get('expiry_date')
        issuing_state = request.form.get('issuing_state')
        
        if not all([customer_id, license_number, license_type, issue_date, expiry_date, issuing_state]):
            return jsonify({'success': False, 'message': 'All license fields are required'}), 400
        
        # Validate expiry date
        expiry = datetime.strptime(expiry_date, '%Y-%m-%d').date()
        if expiry < datetime.now().date():
            return jsonify({'success': False, 'message': 'License has expired'}), 400
        
        # Save file
        filename = secure_filename(f"{customer_id}_{license_number}_{file.filename}")
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Insert into database
        connection = get_db_connection('customers')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Check if license already exists
        cursor.execute("SELECT license_id FROM driving_licenses WHERE license_number = %s", (license_number,))
        if cursor.fetchone():
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'License number already registered'}), 400
        
        insert_query = """
        INSERT INTO driving_licenses (
            customer_id, license_number, license_type, issue_date, 
            expiry_date, issuing_state, document_path, verification_status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, 'pending')
        """
        
        cursor.execute(insert_query, (
            customer_id, license_number, license_type, issue_date, 
            expiry_date, issuing_state, file_path
        ))
        
        connection.commit()
        license_id = cursor.lastrowid
        
        log_audit(customer_id, 'LICENSE_UPLOAD', f'License {license_number} uploaded', request.remote_addr)
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': 'License uploaded successfully! Awaiting verification.',
            'license_id': license_id
        }), 201
        
    except Exception as e:
        print(f"License upload error: {e}")
        return jsonify({'success': False, 'message': f'License upload failed: {str(e)}'}), 500

@app.route('/api/license/<int:customer_id>', methods=['GET'])
def get_customer_license(customer_id):
    """Get customer's driving license"""
    try:
        connection = get_db_connection('customers')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT license_id, license_number, license_type, issue_date, 
               expiry_date, issuing_state, verification_status, uploaded_at
        FROM driving_licenses
        WHERE customer_id = %s
        ORDER BY uploaded_at DESC
        LIMIT 1
        """
        cursor.execute(query, (customer_id,))
        license_data = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not license_data:
            return jsonify({'success': False, 'message': 'No license found'}), 404
        
        return jsonify({
            'success': True,
            'license': license_data
        }), 200
        
    except Exception as e:
        print(f"Error fetching license: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch license'}), 500

# ============================================
# VEHICLE ENDPOINTS
# ============================================

@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    """Get all vehicles with filters"""
    try:
        fuel_type = request.args.get('fuel_type')
        category = request.args.get('category')
        status = request.args.get('status', 'available')
        location = request.args.get('location')
        
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            v.vehicle_id, v.make, v.model, v.year, v.color,
            v.license_plate, v.fuel_type, v.transmission_type,
            v.seating_capacity, v.current_mileage, v.location,
            v.daily_rate, v.vehicle_status, v.features, v.image_url,
            c.category_id, c.category_name, c.description
        FROM vehicles v
        JOIN categories c ON v.category_id = c.category_id
        WHERE 1=1
        """
        params = []
        
        if status:
            query += " AND v.vehicle_status = %s"
            params.append(status)
        
        if fuel_type:
            query += " AND v.fuel_type = %s"
            params.append(fuel_type)
        
        if category:
            query += " AND v.category_id = %s"
            params.append(int(category))
        
        if location:
            query += " AND v.location LIKE %s"
            params.append(f"%{location}%")
        
        query += " ORDER BY v.daily_rate, v.make, v.model"
        
        cursor.execute(query, params)
        vehicles = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'vehicles': vehicles,
            'count': len(vehicles)
        }), 200
        
    except Exception as e:
        print(f"Error fetching vehicles: {e}")
        return jsonify({'success': False, 'message': f'Failed to fetch vehicles: {str(e)}'}), 500

@app.route('/api/vehicle/<int:vehicle_id>', methods=['GET'])
def get_vehicle(vehicle_id):
    """Get single vehicle details"""
    try:
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            v.*, c.category_name, c.description as category_description
        FROM vehicles v
        JOIN categories c ON v.category_id = c.category_id
        WHERE v.vehicle_id = %s
        """
        cursor.execute(query, (vehicle_id,))
        vehicle = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not vehicle:
            return jsonify({'success': False, 'message': 'Vehicle not found'}), 404
        
        return jsonify({
            'success': True,
            'vehicle': vehicle
        }), 200
        
    except Exception as e:
        print(f"Error fetching vehicle: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch vehicle'}), 500

@app.route('/api/vehicle', methods=['POST'])
def add_vehicle():
    """Add a new vehicle (Admin only)"""
    try:
        data = request.get_json()
        
        required_fields = [
            'category_id', 'make', 'model', 'year', 'color', 'license_plate',
            'vin', 'fuel_type', 'transmission_type', 'seating_capacity',
            'location', 'daily_rate'
        ]
        
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'message': f'Missing field: {field}'}), 400
        
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Check if license plate or VIN already exists
        cursor.execute("SELECT vehicle_id FROM vehicles WHERE license_plate = %s OR vin = %s", 
                      (data['license_plate'], data['vin']))
        if cursor.fetchone():
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Vehicle with this license plate or VIN already exists'}), 400
        
        insert_query = """
        INSERT INTO vehicles (
            category_id, make, model, year, color, license_plate, vin,
            fuel_type, transmission_type, seating_capacity, current_mileage,
            location, daily_rate, vehicle_status, features, image_url
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(insert_query, (
            data['category_id'], data['make'], data['model'], data['year'],
            data['color'], data['license_plate'], data['vin'], data['fuel_type'],
            data['transmission_type'], data['seating_capacity'],
            data.get('current_mileage', 0), data['location'], data['daily_rate'],
            data.get('vehicle_status', 'available'), data.get('features', ''),
            data.get('image_url', '')
        ))
        
        connection.commit()
        vehicle_id = cursor.lastrowid
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': 'Vehicle added successfully!',
            'vehicle_id': vehicle_id
        }), 201
        
    except Exception as e:
        print(f"Error adding vehicle: {e}")
        return jsonify({'success': False, 'message': f'Failed to add vehicle: {str(e)}'}), 500

@app.route('/api/vehicle/<int:vehicle_id>', methods=['PUT'])
def update_vehicle(vehicle_id):
    """Update vehicle details (Admin only)"""
    try:
        data = request.get_json()
        
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Build update query dynamically
        update_fields = []
        params = []
        
        allowed_fields = [
            'color', 'current_mileage', 'location', 'daily_rate',
            'vehicle_status', 'features', 'image_url', 'transmission_type'
        ]
        
        for field in allowed_fields:
            if field in data:
                update_fields.append(f"{field} = %s")
                params.append(data[field])
        
        if not update_fields:
            return jsonify({'success': False, 'message': 'No fields to update'}), 400
        
        params.append(vehicle_id)
        query = f"UPDATE vehicles SET {', '.join(update_fields)} WHERE vehicle_id = %s"
        
        cursor.execute(query, params)
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return jsonify({'success': True, 'message': 'Vehicle updated successfully'}), 200
        
    except Exception as e:
        print(f"Error updating vehicle: {e}")
        return jsonify({'success': False, 'message': 'Failed to update vehicle'}), 500

@app.route('/api/vehicle/<int:vehicle_id>', methods=['DELETE'])
def delete_vehicle(vehicle_id):
    """Delete/retire a vehicle (Admin only)"""
    try:
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Instead of deleting, mark as retired
        cursor.execute(
            "UPDATE vehicles SET vehicle_status = 'retired' WHERE vehicle_id = %s",
            (vehicle_id,)
        )
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return jsonify({'success': True, 'message': 'Vehicle retired successfully'}), 200
        
    except Exception as e:
        print(f"Error retiring vehicle: {e}")
        return jsonify({'success': False, 'message': 'Failed to retire vehicle'}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all vehicle categories"""
    try:
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM categories ORDER BY daily_rate")
        categories = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'categories': categories
        }), 200
        
    except Exception as e:
        print(f"Error fetching categories: {e}")
        return jsonify({'success': False, 'message': f'Failed to fetch categories: {str(e)}'}), 500

# ============================================
# BOOKING ENDPOINTS
# ============================================

@app.route('/api/booking/check-availability', methods=['POST'])
def check_availability():
    """Check if a vehicle is available for booking"""
    try:
        data = request.get_json()
        vehicle_id = data.get('vehicle_id')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if not all([vehicle_id, start_date, end_date]):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Check vehicle status
        cursor.execute("SELECT vehicle_status FROM vehicles WHERE vehicle_id = %s", (vehicle_id,))
        vehicle = cursor.fetchone()
        
        if not vehicle:
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Vehicle not found'}), 404
        
        if vehicle['vehicle_status'] != 'available':
            cursor.close()
            connection.close()
            return jsonify({
                'success': True,
                'available': False,
                'message': f'Vehicle is currently {vehicle["vehicle_status"]}'
            }), 200
        
        # Check for booking conflicts
        query = """
        SELECT COUNT(*) as conflict_count
        FROM bookings
        WHERE vehicle_id = %s
        AND booking_status IN ('confirmed', 'active', 'pending')
        AND (
            (start_date <= %s AND end_date >= %s)
            OR (start_date <= %s AND end_date >= %s)
            OR (start_date >= %s AND end_date <= %s)
        )
        """
        cursor.execute(query, (vehicle_id, start_date, start_date, end_date, end_date, start_date, end_date))
        result = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        available = result['conflict_count'] == 0
        
        return jsonify({
            'success': True,
            'available': available,
            'message': 'Vehicle is available' if available else 'Vehicle is already booked for these dates'
        }), 200
        
    except Exception as e:
        print(f"Error checking availability: {e}")
        return jsonify({'success': False, 'message': 'Failed to check availability'}), 500

@app.route('/api/booking', methods=['POST'])
def create_booking():
    """Create a new booking"""
    try:
        data = request.get_json()
        
        customer_id = data.get('customer_id')
        vehicle_id = data.get('vehicle_id')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        pickup_location = data.get('pickup_location')
        dropoff_location = data.get('dropoff_location')
        
        if not all([customer_id, vehicle_id, start_date, end_date, pickup_location, dropoff_location]):
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        # Calculate total days and amount
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        total_days = (end - start).days
        
        if total_days < 1:
            return jsonify({'success': False, 'message': 'End date must be after start date'}), 400
        
        # Get vehicle daily rate
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT daily_rate, vehicle_status FROM vehicles WHERE vehicle_id = %s", (vehicle_id,))
        vehicle = cursor.fetchone()
        
        if not vehicle:
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Vehicle not found'}), 404
        
        if vehicle['vehicle_status'] != 'available':
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Vehicle is not available'}), 400
        
        daily_rate = vehicle['daily_rate']
        total_amount = daily_rate * total_days
        
        # Create booking
        insert_query = """
        INSERT INTO bookings (
            customer_id, vehicle_id, start_date, end_date,
            pickup_location, dropoff_location, total_days,
            daily_rate, total_amount, booking_status, payment_status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending', 'pending')
        """
        
        cursor.execute(insert_query, (
            customer_id, vehicle_id, start_date, end_date,
            pickup_location, dropoff_location, total_days,
            daily_rate, total_amount
        ))
        
        connection.commit()
        booking_id = cursor.lastrowid
        
        # Update vehicle status
        cursor.execute("UPDATE vehicles SET vehicle_status = 'rented' WHERE vehicle_id = %s", (vehicle_id,))
        connection.commit()
        
        log_audit(customer_id, 'BOOKING_CREATED', f'Booking {booking_id} created for vehicle {vehicle_id}', request.remote_addr)
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': 'Booking created successfully!',
            'booking_id': booking_id,
            'total_amount': float(total_amount)
        }), 201
        
    except Exception as e:
        print(f"Error creating booking: {e}")
        return jsonify({'success': False, 'message': f'Failed to create booking: {str(e)}'}), 500

@app.route('/api/bookings/customer/<int:customer_id>', methods=['GET'])
def get_customer_bookings(customer_id):
    """Get all bookings for a customer"""
    try:
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            b.booking_id, b.start_date, b.end_date, b.total_days,
            b.total_amount, b.booking_status, b.payment_status,
            b.pickup_location, b.dropoff_location, b.created_at,
            v.make, v.model, v.year, v.license_plate, v.image_url, v.fuel_type
        FROM bookings b
        JOIN vehicles v ON b.vehicle_id = v.vehicle_id
        WHERE b.customer_id = %s
        ORDER BY b.created_at DESC
        """
        cursor.execute(query, (customer_id,))
        bookings = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'bookings': bookings,
            'count': len(bookings)
        }), 200
        
    except Exception as e:
        print(f"Error fetching bookings: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch bookings'}), 500

@app.route('/api/booking/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    """Get booking details"""
    try:
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            b.*, v.make, v.model, v.year, v.license_plate, v.image_url
        FROM bookings b
        JOIN vehicles v ON b.vehicle_id = v.vehicle_id
        WHERE b.booking_id = %s
        """
        cursor.execute(query, (booking_id,))
        booking = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not booking:
            return jsonify({'success': False, 'message': 'Booking not found'}), 404
        
        return jsonify({
            'success': True,
            'booking': booking
        }), 200
        
    except Exception as e:
        print(f"Error fetching booking: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch booking'}), 500

@app.route('/api/booking/<int:booking_id>/cancel', methods=['PUT'])
def cancel_booking(booking_id):
    """Cancel a booking"""
    try:
        connection = get_db_connection('vehicles')
        if not connection:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Get booking details
        cursor.execute("SELECT vehicle_id, customer_id, booking_status FROM bookings WHERE booking_id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if not booking:
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Booking not found'}), 404
        
        if booking['booking_status'] in ['completed', 'cancelled']:
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Cannot cancel this booking'}), 400
        
        # Cancel booking
        cursor.execute(
            "UPDATE bookings SET booking_status = 'cancelled' WHERE booking_id = %s",
            (booking_id,)
        )
        
        # Make vehicle available again
        cursor.execute(
            "UPDATE vehicles SET vehicle_status = 'available' WHERE vehicle_id = %s",
            (booking['vehicle_id'],)
        )
        
        connection.commit()
        
        log_audit(booking['customer_id'], 'BOOKING_CANCELLED', f'Booking {booking_id} cancelled', request.remote_addr)
        
        cursor.close()
        connection.close()
        
        return jsonify({'success': True, 'message': 'Booking cancelled successfully'}), 200
        
    except Exception as e:
        print(f"Error cancelling booking: {e}")
        return jsonify({'success': False, 'message': 'Failed to cancel booking'}), 500

# ============================================
# DATABASE TEST ENDPOINT
# ============================================

@app.route('/api/test-db', methods=['GET'])
def test_db():
    """Test database connections"""
    try:
        results = {}
        
        # Test customer database
        connection = get_db_connection('customers')
        if connection:
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM customers")
            results['total_customers'] = cursor.fetchone()[0]
            cursor.close()
            connection.close()
        
        # Test vehicles database
        connection = get_db_connection('vehicles')
        if connection:
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM vehicles")
            results['total_vehicles'] = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM bookings")
            results['total_bookings'] = cursor.fetchone()[0]
            cursor.close()
            connection.close()
        
        return jsonify({
            'success': True,
            'message': 'All databases connected successfully!',
            'stats': results
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'message': 'Internal server error'}), 500

# ==================== ADMIN AUTHENTICATION ROUTES ====================

import bcrypt
# ==================== ADMIN AUTHENTICATION ROUTES ====================

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password required'}), 400

        conn = get_db_connection('customers')  # ✅ FIXED: Added 'customers' parameter
        if not conn:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
            
        cursor = conn.cursor(dictionary=True)

        cursor.execute('SELECT * FROM admins WHERE email = %s AND is_active = 1', (email,))
        admin = cursor.fetchone()

        if not admin:
            conn.close()
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

        # Check password using bcrypt
        if not bcrypt.checkpw(password.encode('utf-8'), admin['password_hash'].encode('utf-8')):
            conn.close()
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

        session_token = secrets.token_urlsafe(32)

        cursor.execute(
            'INSERT INTO admin_sessions (admin_id, session_token) VALUES (%s, %s)',
            (admin['admin_id'], session_token)
        )
        cursor.execute(
            'UPDATE admins SET last_login = %s WHERE admin_id = %s',
            (datetime.now(), admin['admin_id'])
        )
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': 'Login successful',
            'session_token': session_token,
            'admin': {
                'admin_id': admin['admin_id'],
                'name': admin['name'],
                'email': admin['email'],
                'role': admin['role']
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

    
    
@app.route('/api/admin/verify', methods=['POST'])
def verify_admin():
    try:
        data = request.get_json()
        session_token = data.get('session_token')

        if not session_token:
            return jsonify({'success': False, 'message': 'No session token'}), 401

        conn = get_db_connection('customers')  # ✅ FIXED: Added 'customers' parameter
        if not conn:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
            
        cursor = conn.cursor(dictionary=True)

        cursor.execute('''
            SELECT a.* FROM admins a
            JOIN admin_sessions s ON a.admin_id = s.admin_id
            WHERE s.session_token = %s AND a.is_active = 1
        ''', (session_token,))

        admin = cursor.fetchone()
        conn.close()

        if not admin:
            return jsonify({'success': False, 'message': 'Invalid session'}), 401

        return jsonify({
            'success': True,
            'admin': {
                'admin_id': admin['admin_id'],
                'name': admin['name'],
                'email': admin['email'],
                'role': admin['role']
            }
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500




@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    try:
        data = request.get_json()
        session_token = data.get('session_token')

        if not session_token:
            return jsonify({'success': False, 'message': 'No session token'}), 400

        conn = get_db_connection('customers')  # ✅ FIXED: Added 'customers' parameter
        if not conn:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
            
        cursor = conn.cursor()

        cursor.execute('DELETE FROM admin_sessions WHERE session_token = %s', (session_token,))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': 'Logged out successfully'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    
    


    




# ============================================
# RUN APPLICATION
# ============================================

if __name__ == '__main__':
    print("=" * 60)
    print("🚗 GreenMove VRMS API Starting...")
    print("=" * 60)
    print("✅ Server running on: http://localhost:5000")
    print("✅ Test endpoint: http://localhost:5000/api/test-db")
    print("=" * 60)
    print("\n📋 Available Endpoints:")
    print("   Authentication:")
    print("   - POST /api/register")
    print("   - POST /api/login")
    print("   - POST /api/logout")
    print("\n   Customer:")
    print("   - GET  /api/customer/<id>")
    print("   - PUT  /api/customer/<id>")
    print("\n   License:")
    print("   - POST /api/license")
    print("   - GET  /api/license/<customer_id>")
    print("\n   Vehicles:")
    print("   - GET  /api/vehicles")
    print("   - GET  /api/vehicle/<id>")
    print("   - POST /api/vehicle")
    print("   - PUT  /api/vehicle/<id>")
    print("   - DEL  /api/vehicle/<id>")
    print("   - GET  /api/categories")
    print("\n   Bookings:")
    print("   - POST /api/booking/check-availability")
    print("   - POST /api/booking")
    print("   - GET  /api/booking/<id>")
    print("   - GET  /api/bookings/customer/<id>")
    print("   - PUT  /api/booking/<id>/cancel")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)