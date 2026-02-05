#!/bin/bash
# ============================================
# GreenMove VRMS - Complete Setup Script
# No Heavy Encryption - Simple & Fast
# ============================================

echo "============================================"
echo "🚗 GreenMove VRMS - Complete Setup"
echo "============================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Create databases
echo "📋 Step 1: Creating databases..."
mysql -u root -pheroalish69 -e "CREATE DATABASE IF NOT EXISTS greenmove_vrms;" 2>/dev/null
mysql -u root -pheroalish69 -e "CREATE DATABASE IF NOT EXISTS greenmove_rentals;" 2>/dev/null
echo -e "${GREEN}✅ Databases created!${NC}"
echo ""

# Step 2: Create new MySQL user without heavy encryption
echo "📋 Step 2: Creating MySQL user (no heavy encryption)..."
mysql -u root -pheroalish69 -e "DROP USER IF EXISTS 'greenmove'@'localhost';" 2>/dev/null
mysql -u root -pheroalish69 -e "CREATE USER 'greenmove'@'localhost' IDENTIFIED WITH mysql_native_password BY 'greenmove123';"
mysql -u root -pheroalish69 -e "GRANT ALL PRIVILEGES ON greenmove_vrms.* TO 'greenmove'@'localhost';"
mysql -u root -pheroalish69 -e "GRANT ALL PRIVILEGES ON greenmove_rentals.* TO 'greenmove'@'localhost';"
mysql -u root -pheroalish69 -e "FLUSH PRIVILEGES;"
echo -e "${GREEN}✅ User 'greenmove' created!${NC}"
echo ""

# Step 3: Setup customers database
echo "📋 Step 3: Setting up Customers Database..."
mysql -u greenmove -pgreenmove123 greenmove_vrms < setup_customers_fixed.sql
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Customers database ready!${NC}"
else
    echo -e "${RED}❌ Error setting up customers database${NC}"
    exit 1
fi
echo ""

# Step 4: Setup vehicles database
echo "📋 Step 4: Setting up Vehicles Database..."
mysql -u greenmove -pgreenmove123 greenmove_rentals < setup_vehicles_db.sql
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Vehicles database ready!${NC}"
else
    echo -e "${RED}❌ Error setting up vehicles database${NC}"
    exit 1
fi
echo ""

# Step 5: Verify setup
echo "============================================"
echo "📊 Database Statistics"
echo "============================================"
echo ""

echo "Customers Database:"
mysql -u greenmove -pgreenmove123 -e "
USE greenmove_vrms;
SELECT 'Customers' as Table_Name, COUNT(*) as Count FROM customers
UNION ALL
SELECT 'Driving Licenses', COUNT(*) FROM driving_licenses
UNION ALL
SELECT 'User Sessions', COUNT(*) FROM user_sessions
UNION ALL
SELECT 'Audit Logs', COUNT(*) FROM audit_logs;
"
echo ""

echo "Vehicles Database:"
mysql -u greenmove -pgreenmove123 -e "
USE greenmove_rentals;
SELECT 'Categories' as Table_Name, COUNT(*) as Count FROM categories
UNION ALL
SELECT 'Vehicles', COUNT(*) FROM vehicles
UNION ALL
SELECT 'Bookings', COUNT(*) FROM bookings;
"
echo ""

echo "============================================"
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo "============================================"
echo ""
echo -e "${YELLOW}📝 Database Credentials:${NC}"
echo "  Host: localhost"
echo "  User: greenmove"
echo "  Password: greenmove123"
echo "  Databases: greenmove_vrms, greenmove_rentals"
echo ""
echo -e "${YELLOW}👤 Test Login Accounts:${NC}"
echo "  Email: john.smith@example.com"
echo "  Email: sarah.johnson@example.com"
echo "  Email: test@greenmove.com"
echo "  Password (all): password123"
echo ""
echo -e "${YELLOW}📊 Sample Data Created:${NC}"
echo "  ✅ 4 test customers"
echo "  ✅ 4 driving licenses"
echo "  ✅ 6 vehicle categories"
echo "  ✅ 15 vehicles"
echo ""
echo -e "${YELLOW}🔧 Update Your app.py:${NC}"
echo "  Change database config to:"
echo "    'user': 'greenmove'"
echo "    'password': 'greenmove123'"
echo ""
echo -e "${YELLOW}▶️  Next Steps:${NC}"
echo "  1. Update app.py with new credentials"
echo "  2. Run: python app.py"
echo "  3. Test: curl http://localhost:5000/api/test-db"
echo "============================================"