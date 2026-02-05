# GreenMove VRMS - Complete Deployment Guide

## 📋 System Overview

The GreenMove Vehicle Rental Management System (VRMS) is a comprehensive platform for Kent Institute Australia SENG205 project that includes:
- **Backend**: Python Flask REST API with comprehensive endpoints
- **Frontend**: Modern HTML/CSS/JavaScript interfaces
- **Database**: MySQL with 2 databases (customer management + vehicle/booking management)

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Setup Databases
```bash
mysql -u root -p
# Enter password, then:
SOURCE database_and_table.sql;
SOURCE vehiclelist.sql;
```

### Step 2: Configure Backend
Edit `app.py` lines 17-29 and change password:
```python
'password': 'YOUR_ACTUAL_MYSQL_PASSWORD'
```

### Step 3: Start Server
```bash
pip install -r requirements.txt
python app.py
```

### Step 4: Test
Open browser: `http://localhost:5000/api/test-db`

✅ If you see success message, you're ready!

---

## 📦 Detailed Installation

### Prerequisites
- Python 3.8 or higher
- MySQL Server 8.0 or higher
- Modern web browser
- pip package manager

### Database Setup

1. **Start MySQL**
   ```bash
   # Check if MySQL is running
   mysql --version
   
   # Start MySQL if needed
   # Windows: net start MySQL80
   # macOS: brew services start mysql
   # Linux: sudo systemctl start mysql
   ```

2. **Create Databases**
   
   Run the SQL scripts in MySQL:
   ```sql
   -- Creates: greenmove_vrms database
   SOURCE /path/to/database_and_table.sql;
   
   -- Creates: greenmove_rentals database  
   SOURCE /path/to/vehiclelist.sql;
   ```

3. **Verify Setup**
   ```sql
   SHOW DATABASES;
   -- Should show: greenmove_vrms and greenmove_rentals
   
   USE greenmove_vrms;
   SHOW TABLES;
   -- Should show: customers, driving_licenses, user_sessions, etc.
   
   USE greenmove_rentals;
   SHOW TABLES;
   -- Should show: categories, vehicles, bookings
   ```

### Backend Installation

1. **Install Dependencies**
   ```bash
   # Using requirements.txt
   pip install -r requirements.txt
   
   # OR install individually:
   pip install Flask==3.0.0
   pip install Flask-CORS==4.0.0
   pip install mysql-connector-python==8.2.0
   pip install bcrypt==4.1.1
   pip install Werkzeug==3.0.1
   ```

2. **Configure Database Credentials**
   
   Open `app.py` and update:
   ```python
   # Lines 17-22
   DB_CONFIG_CUSTOMERS = {
       'host': 'localhost',
       'user': 'root',
       'password': 'YOUR_PASSWORD',  # ⚠️ CHANGE THIS
       'database': 'greenmove_vrms',
       'port': 3306
   }
   
   # Lines 24-29
   DB_CONFIG_VEHICLES = {
       'host': 'localhost',
       'user': 'root',
       'password': 'YOUR_PASSWORD',  # ⚠️ CHANGE THIS
       'database': 'greenmove_rentals',
       'port': 3306
   }
   ```

3. **Start Flask Server**
   ```bash
   python app.py
   ```
   
   Expected output:
   ```
   ============================================================
   🚗 GreenMove VRMS API Starting...
   ============================================================
   ✅ Server running on: http://localhost:5000
   ✅ Test endpoint: http://localhost:5000/api/test-db
   ============================================================
   ```

4. **Test API Connection**
   
   Open browser: `http://localhost:5000/api/test-db`
   
   Should return:
   ```json
   {
     "success": true,
     "message": "All databases connected successfully!",
     "stats": {
       "total_customers": 3,
       "total_vehicles": 20,
       "total_bookings": 4
     }
   }
   ```

### Frontend Setup

**Option 1: Direct File Access (Simple)**
- Just open the HTML files directly in your browser
- Works but CORS might cause issues

**Option 2: Local Server (Recommended)**
```bash
# Python 3
python -m http.server 8000

# Then open: http://localhost:8000/loginpage.html
```

**Test Accounts:**
```
Email: john.smith@example.com
Password: password123

Email: sarah.johnson@example.com  
Password: password123
```

---

## 🎯 Complete Feature List

### Customer Features
✅ User Registration with validation
✅ Secure Login/Logout
✅ Profile Management
✅ Driving License Upload
✅ Vehicle Browsing with Filters
✅ Real-time Availability Check
✅ Booking Creation
✅ Booking History
✅ Booking Cancellation

### Admin Features (NEW!)
✅ Add New Vehicles
✅ Update Vehicle Details
✅ Retire Vehicles
✅ View Fleet Statistics
✅ Real-time Inventory Management
✅ Category Management

### Security Features
✅ Password Hashing (bcrypt)
✅ Session Token Management
✅ Input Validation
✅ Age Verification (18+)
✅ Audit Logging
✅ IP Tracking
✅ CORS Protection

---

## 📁 Complete File Structure

```
greenmove-vrms/
│
├── Backend
│   ├── app.py                 # Main Flask API (NEW - Enhanced)
│   └── requirements.txt       # Python dependencies
│
├── Frontend
│   ├── loginpage.html        # Login/Registration
│   ├── dashboard.html        # Customer Dashboard
│   ├── vehiclelist.html      # Vehicle Browser
│   └── admin_panel.html      # Admin Panel (NEW)
│
├── Database
│   ├── database_and_table.sql  # Customer DB Schema
│   └── vehiclelist.sql         # Vehicle DB Schema
│
├── Documentation
│   └── DEPLOYMENT_GUIDE.md    # This file
│
└── Uploads (auto-created)
    └── licenses/              # License documents
```

---

## 🔌 Complete API Reference

### Base URL
```
http://localhost:5000/api
```

### Authentication Endpoints

**POST /api/register**
Register new customer
```json
{
  "firstName": "John",
  "lastName": "Smith",
  "email": "john@example.com",
  "phone": "0412345678",
  "password": "password123",
  "dob": "1990-01-15",
  "address": "123 Main St",
  "city": "Melbourne",
  "state": "VIC",
  "postcode": "3000"
}
```

**POST /api/login**
Customer login
```json
{
  "email": "john@example.com",
  "password": "password123"
}
```

**POST /api/logout**
Logout (requires Bearer token in headers)

### Customer Endpoints

**GET /api/customer/:id**
Get customer profile

**PUT /api/customer/:id**
Update customer profile
```json
{
  "phone": "0412345678",
  "address": "New Address",
  "city": "Melbourne",
  "state": "VIC",
  "postcode": "3000"
}
```

### License Endpoints

**POST /api/license**
Upload driving license (multipart/form-data)
```
Fields:
- customer_id
- license_number
- license_type
- issue_date
- expiry_date
- issuing_state
- license_document (file)
```

**GET /api/license/:customer_id**
Get customer's license

### Vehicle Endpoints

**GET /api/vehicles**
Get all vehicles
```
Query Parameters:
?fuel_type=electric
?category=1
?status=available
?location=Melbourne
```

**GET /api/vehicle/:id**
Get single vehicle details

**POST /api/vehicle** (Admin)
Add new vehicle
```json
{
  "category_id": 1,
  "make": "Tesla",
  "model": "Model 3",
  "year": 2023,
  "color": "White",
  "license_plate": "EV-999-VIC",
  "vin": "5YJ3E1EA1KF999999",
  "fuel_type": "electric",
  "transmission_type": "automatic",
  "seating_capacity": 5,
  "current_mileage": 0,
  "location": "Melbourne CBD",
  "daily_rate": 65.00,
  "vehicle_status": "available",
  "features": "Autopilot, Premium Audio",
  "image_url": "https://example.com/image.jpg"
}
```

**PUT /api/vehicle/:id** (Admin)
Update vehicle
```json
{
  "location": "South Melbourne",
  "vehicle_status": "maintenance",
  "daily_rate": 70.00
}
```

**DELETE /api/vehicle/:id** (Admin)
Retire vehicle

**GET /api/categories**
Get all vehicle categories

### Booking Endpoints

**POST /api/booking/check-availability**
Check vehicle availability
```json
{
  "vehicle_id": 1,
  "start_date": "2026-02-10",
  "end_date": "2026-02-15"
}
```

**POST /api/booking**
Create new booking
```json
{
  "customer_id": 1,
  "vehicle_id": 1,
  "start_date": "2026-02-10",
  "end_date": "2026-02-15",
  "pickup_location": "Melbourne CBD",
  "dropoff_location": "Melbourne CBD"
}
```

**GET /api/booking/:id**
Get booking details

**GET /api/bookings/customer/:id**
Get all customer bookings

**PUT /api/booking/:id/cancel**
Cancel booking

---

## 🔧 Configuration Guide

### Environment Variables (Optional)
Create `.env` file:
```env
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
FLASK_SECRET_KEY=your-secret-key-here
FLASK_ENV=development
```

### CORS Configuration
For production, update CORS settings in `app.py`:
```python
CORS(app, 
     origins=['https://yourdomain.com'],
     supports_credentials=True)
```

### Production Settings
Before deployment:
1. Set `debug=False` in `app.run()`
2. Use environment variables for credentials
3. Enable HTTPS
4. Set up proper logging
5. Configure firewall rules

---

## 🐛 Troubleshooting

### Database Issues

**Error: Access denied for user 'root'@'localhost'**
```bash
# Reset MySQL password
mysql -u root
ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
```

**Error: Unknown database 'greenmove_vrms'**
```bash
# Re-run SQL scripts
mysql -u root -p < database_and_table.sql
mysql -u root -p < vehiclelist.sql
```

**Error: Foreign key constraint fails**
- Ensure parent records exist (categories before vehicles)
- Check customer exists before creating booking
- Verify vehicle exists before booking

### Backend Issues

**Error: ModuleNotFoundError**
```bash
# Reinstall dependencies
pip uninstall Flask Flask-CORS mysql-connector-python bcrypt
pip install -r requirements.txt
```

**Error: Port 5000 already in use**
```python
# Change port in app.py
app.run(port=5001)

# Update API_BASE in HTML files to:
const API_BASE = 'http://localhost:5001/api';
```

**Error: Database connection failed**
```python
# Test MySQL connection
mysql -u root -p

# Check credentials in app.py match MySQL
```

### Frontend Issues

**Error: CORS policy blocking requests**
```python
# Ensure Flask-CORS is installed
pip install Flask-CORS

# Or serve frontend from same origin
python -m http.server 5000
```

**Error: 401 Unauthorized**
- Check session token is stored in localStorage
- Verify token is sent in Authorization header
- Try logging in again

**Error: Vehicle images not loading**
- Check image URLs are valid
- Verify internet connection
- Use placeholder images if needed

---

## 📊 Database Schema Details

### greenmove_vrms Database

**customers table**
- Primary key: customer_id
- Unique: email, phone
- Password hashed with bcrypt
- Account status tracking
- Email/phone verification flags

**driving_licenses table**
- Foreign key: customer_id
- Unique: license_number
- Document path storage
- Verification workflow
- Expiry date validation

**user_sessions table**
- Foreign key: customer_id
- Session token (unique, secure)
- IP address tracking
- Activity timestamps
- Active session flag

**audit_logs table**
- Foreign key: customer_id (nullable)
- Action type and description
- IP address logging
- Timestamp recording

### greenmove_rentals Database

**categories table**
- Primary key: category_id
- Unique: category_name
- Daily rate per category

**vehicles table**
- Primary key: vehicle_id
- Foreign key: category_id
- Unique: license_plate, vin
- Status tracking
- Location management
- Features and images

**bookings table**
- Primary key: booking_id
- Foreign keys: customer_id, vehicle_id
- Date range tracking
- Payment status
- Booking status workflow

---

## ✅ Testing Procedures

### Manual Testing Checklist

**Database Tests:**
- [ ] Both databases created
- [ ] All tables present
- [ ] Sample data inserted
- [ ] Foreign keys working

**Backend Tests:**
- [ ] Flask server starts
- [ ] Database connections successful
- [ ] All endpoints responding
- [ ] Error handling working

**Frontend Tests:**
- [ ] Can register new user
- [ ] Can login
- [ ] Can view dashboard
- [ ] Can browse vehicles
- [ ] Can filter vehicles
- [ ] Can create booking
- [ ] Admin panel accessible

**Integration Tests:**
- [ ] Registration updates database
- [ ] Login creates session
- [ ] Vehicle addition reflects immediately
- [ ] Booking updates vehicle status
- [ ] Cancellation makes vehicle available

---

## 🚀 Production Deployment

### Using Gunicorn (Recommended)
```bash
# Install Gunicorn
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# With logging
gunicorn -w 4 -b 0.0.0.0:5000 app:app --access-logfile access.log --error-logfile error.log
```

### Using nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### SSL Certificate (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

---

## 📈 Performance Optimization

### Database Optimization
```sql
-- Add indexes for faster queries
CREATE INDEX idx_customer_email ON customers(email);
CREATE INDEX idx_vehicle_status ON vehicles(vehicle_status);
CREATE INDEX idx_booking_dates ON bookings(start_date, end_date);

-- Regular maintenance
OPTIMIZE TABLE customers;
OPTIMIZE TABLE vehicles;
OPTIMIZE TABLE bookings;
```

### Backend Optimization
- Use connection pooling
- Implement caching (Redis)
- Enable gzip compression
- Optimize query performance

---

## 🎓 Project Requirements Compliance

### SENG205 Project Objectives

✅ **Customer Enrolment**
- Online registration implemented
- Centralized customer database
- Driving license records
- Rental history tracking

✅ **Booking & Reservation Management**
- Vehicle search and filtering
- Online reservation system
- Booking extensions/cancellations
- Availability checking

✅ **Vehicle Tracking & Monitoring**
- Vehicle status tracking
- Location management
- Maintenance status
- Real-time inventory

✅ **Admin Management**
- Vehicle CRUD operations
- Fleet monitoring
- Statistics dashboard
- Status updates

### Additional Features Implemented
- Secure authentication system
- Session management
- Audit logging
- License verification
- CORS protection
- Input validation
- Error handling
- RESTful API design

---

## 📞 Support & Documentation

### Getting Help
1. Check this deployment guide
2. Review error messages in terminal
3. Check browser console (F12)
4. Verify database connections
5. Test API endpoints individually

### Useful Commands
```bash
# Check MySQL status
systemctl status mysql

# View Flask logs
tail -f flask.log

# Test API endpoint
curl http://localhost:5000/api/test-db

# Check Python version
python --version

# List installed packages
pip list
```

---

## 📝 Notes for Submission

**What to Submit:**
1. All source code files
2. Database SQL scripts
3. This deployment guide
4. Screenshots of working application
5. Test results

**What to Demonstrate:**
1. User registration and login
2. Vehicle browsing
3. Booking creation
4. Admin panel functionality
5. Database integration

---

## 🎉 Success Criteria

Your deployment is successful if:
- ✅ Both databases are created and populated
- ✅ Flask server starts without errors
- ✅ Test endpoint returns success
- ✅ Can register new users
- ✅ Can login with test accounts
- ✅ Can view and filter vehicles
- ✅ Can create bookings
- ✅ Admin panel can add vehicles
- ✅ All CRUD operations work

---

## 📚 Additional Resources

- Flask Documentation: https://flask.palletsprojects.com/
- MySQL Documentation: https://dev.mysql.com/doc/
- Python bcrypt: https://github.com/pyca/bcrypt/
- REST API Best Practices: https://restfulapi.net/

---

**Last Updated:** February 2026
**Project:** GreenMove VRMS
**Course:** SENG205 - Kent Institute Australia
**Term:** T3 2025
