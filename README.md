# 🚗 GreenMove VRMS - Smart Vehicle Rental Management System

A comprehensive, production-ready Vehicle Rental Management System developed for Kent Institute Australia - SENG205 Project.

## 🌟 Project Overview

GreenMove VRMS is a full-stack web application designed to modernize fleet and customer operations for sustainable transport companies. The system provides:

- **Customer Portal**: Registration, login, vehicle browsing, and booking management
- **Admin Dashboard**: Complete vehicle fleet management with CRUD operations
- **Secure Backend**: RESTful API with authentication, session management, and audit logging
- **Database Integration**: MySQL with normalized schema and foreign key relationships

## ✨ Key Features

### Customer Features
- ✅ Secure registration with validation (email, phone, age 18+)
- ✅ Password encryption using bcrypt
- ✅ Driving license upload and verification
- ✅ Real-time vehicle availability checking
- ✅ Advanced filtering (fuel type, category, location)
- ✅ Booking creation and cancellation
- ✅ Personal dashboard with booking history
- ✅ Profile management

### Admin Features (NEW!)
- ✅ Add new vehicles to fleet
- ✅ Update vehicle details (status, location, rates)
- ✅ Retire vehicles from service
- ✅ Real-time fleet statistics
- ✅ Inventory monitoring
- ✅ Category management

### Technical Features
- ✅ RESTful API architecture
- ✅ JWT-style session token authentication
- ✅ CORS protection
- ✅ Input validation and sanitization
- ✅ Comprehensive error handling
- ✅ Audit logging for all actions
- ✅ Responsive design
- ✅ SQL injection prevention

## 🛠️ Technology Stack

### Backend
- **Python 3.8+**: Core programming language
- **Flask 3.0**: Web framework
- **MySQL 8.0+**: Relational database
- **bcrypt**: Password hashing
- **mysql-connector-python**: Database driver

### Frontend
- **HTML5**: Structure
- **CSS3**: Styling with gradients and animations
- **Vanilla JavaScript**: Dynamic functionality
- **Fetch API**: RESTful API communication

### Database
- **greenmove_vrms**: Customer management, licenses, sessions, audit logs
- **greenmove_rentals**: Vehicles, categories, bookings

## 📦 Quick Start

### Prerequisites
```bash
# Required software
- Python 3.8+
- MySQL Server 8.0+
- pip package manager
- Web browser
```

### Installation (3 Steps)

**1. Setup Databases**
```bash
mysql -u root -p
SOURCE database_and_table.sql;
SOURCE vehiclelist.sql;
```

**2. Install & Configure**
```bash
pip install -r requirements.txt
# Edit app.py - Change database password on lines 19 & 28
```

**3. Run**
```bash
python app.py
# Open loginpage.html in browser
```

## 📁 Project Structure

```
greenmove-vrms/
│
├── app.py                    # Flask REST API (Enhanced)
├── requirements.txt          # Python dependencies
│
├── loginpage.html           # Login & Registration
├── dashboard.html           # Customer Dashboard  
├── vehiclelist.html         # Vehicle Browser
├── admin_panel.html         # Admin Panel (NEW)
│
├── database_and_table.sql   # Customer DB
├── vehiclelist.sql          # Vehicle DB
│
├── DEPLOYMENT_GUIDE.md      # Complete setup guide
└── README.md               # This file
```

## 🔌 API Endpoints

### Authentication
```
POST /api/register          - Register new customer
POST /api/login            - Customer login
POST /api/logout           - Logout
```

### Customer Management
```
GET  /api/customer/:id     - Get profile
PUT  /api/customer/:id     - Update profile
```

### Vehicle Management
```
GET  /api/vehicles         - List all vehicles (with filters)
GET  /api/vehicle/:id      - Get vehicle details
POST /api/vehicle          - Add vehicle (Admin)
PUT  /api/vehicle/:id      - Update vehicle (Admin)
DEL  /api/vehicle/:id      - Retire vehicle (Admin)
GET  /api/categories       - List categories
```

### Booking Management
```
POST /api/booking/check-availability  - Check availability
POST /api/booking                     - Create booking
GET  /api/booking/:id                 - Get booking
GET  /api/bookings/customer/:id       - Customer bookings
PUT  /api/booking/:id/cancel          - Cancel booking
```

### System
```
GET  /api/test-db          - Test database connections
```

## 🧪 Testing

### Test Accounts
```
Email: john.smith@example.com
Password: password123

Email: sarah.johnson@example.com
Password: password123
```

### Test Sequence
1. ✅ Start MySQL and Flask server
2. ✅ Visit http://localhost:5000/api/test-db
3. ✅ Register new account
4. ✅ Login and view dashboard
5. ✅ Browse vehicles
6. ✅ Create booking
7. ✅ Access admin panel
8. ✅ Add new vehicle

## 🔐 Security Features

- **Password Security**: bcrypt hashing with salt
- **Session Management**: Secure token generation and tracking
- **Input Validation**: Email, phone, age verification
- **SQL Injection Prevention**: Parameterized queries
- **CORS Protection**: Configured origins
- **Audit Logging**: All actions tracked with IP
- **Age Verification**: 18+ requirement enforced

## 📊 Database Schema

### greenmove_vrms
- `customers` (11 fields) - Customer profiles
- `driving_licenses` (10 fields) - License records
- `user_sessions` (9 fields) - Active sessions
- `password_resets` (7 fields) - Reset tokens
- `audit_logs` (7 fields) - Action tracking

### greenmove_rentals
- `categories` (5 fields) - Vehicle categories
- `vehicles` (17 fields) - Fleet inventory
- `bookings` (14 fields) - Rental bookings

## 🚀 Deployment

### Development
```bash
python app.py
# Server runs on http://localhost:5000
```

### Production (Recommended)
```bash
# Using Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# With nginx reverse proxy
# See DEPLOYMENT_GUIDE.md for details
```

## 🎯 Project Requirements Met

✅ Customer Enrolment System
✅ Booking & Reservation Management  
✅ Vehicle Tracking & Monitoring
✅ Secure Authentication
✅ Database Integration
✅ RESTful API Architecture
✅ Admin Management Interface
✅ Audit Logging System

## 📖 Documentation

See `DEPLOYMENT_GUIDE.md` for:
- Detailed installation instructions
- Complete API reference
- Troubleshooting guide
- Production deployment steps
- Performance optimization tips

## 🐛 Common Issues

**Database Connection Failed**
```bash
# Check MySQL is running
mysql --version
# Update password in app.py
```

**Port Already in Use**
```python
# Change port in app.py line 448
app.run(port=5001)
```

**CORS Errors**
```bash
# Ensure Flask-CORS is installed
pip install Flask-CORS
```

## 🎓 Academic Information

**Course**: SENG205 - Software Engineering  
**Institution**: Kent Institute Australia  
**Term**: T3 2025  
**Project**: Smart Vehicle Rental Management System

## 📝 Features Summary

| Feature | Status | Description |
|---------|--------|-------------|
| User Registration | ✅ | Complete with validation |
| Secure Login | ✅ | bcrypt + session tokens |
| Vehicle Browsing | ✅ | Filter by type, category |
| Booking System | ✅ | Create, view, cancel |
| License Upload | ✅ | Document verification |
| Admin Panel | ✅ | Full vehicle CRUD |
| Audit Logging | ✅ | Track all actions |
| REST API | ✅ | 20+ endpoints |
| Database | ✅ | 2 databases, 8 tables |

## 🔄 Future Enhancements

- GPS tracking integration
- IoT sensor monitoring
- AI-powered chatbot
- Email notifications
- Payment gateway
- Mobile app
- Analytics dashboard
- Maintenance scheduling

## 📞 Support

For issues or questions:
1. Check `DEPLOYMENT_GUIDE.md`
2. Review error logs
3. Test database connections
4. Verify API responses

## 📄 License

Educational project for Kent Institute Australia

## 🙏 Acknowledgments

- Kent Institute Australia Faculty
- SENG205 Course Instructors
- Flask & MySQL Communities

---

**Version**: 2.0  
**Last Updated**: February 2026  
**Status**: Production Ready ✅
