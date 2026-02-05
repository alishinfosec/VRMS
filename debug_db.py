# debug_db.py - Test database connection directly

import pymysql

# Test connection to customers database
print("=" * 60)
print("Testing Database Connections")
print("=" * 60)

# Configuration
DB_CONFIG_CUSTOMERS = {
    'host': 'localhost',
    'user': 'root',
    'password': 'heroalish69',
    'database': 'greenmove_vrms',
    'port': 3306
}

DB_CONFIG_VEHICLES = {
    'host': 'localhost',
    'user': 'root',
    'password': 'heroalish69',
    'database': 'greenmove_rentals',
    'port': 3306
}

# Test Customers Database
print("\n1. Testing CUSTOMERS database (greenmove_vrms)...")
try:
    connection = pymysql.connect(**DB_CONFIG_CUSTOMERS)
    print("   ✅ Connected successfully!")
    
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM customers")
    count = cursor.fetchone()[0]
    print(f"   ✅ Found {count} customers in database")
    
    # Check if tables exist
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print(f"   ✅ Tables in database: {[table[0] for table in tables]}")
    
    cursor.close()
    connection.close()
    print("   ✅ Connection closed successfully")
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")

# Test Vehicles Database
print("\n2. Testing VEHICLES database (greenmove_rentals)...")
try:
    connection = pymysql.connect(**DB_CONFIG_VEHICLES)
    print("   ✅ Connected successfully!")
    
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM vehicles")
    count = cursor.fetchone()[0]
    print(f"   ✅ Found {count} vehicles in database")
    
    cursor.execute("SELECT COUNT(*) FROM bookings")
    count = cursor.fetchone()[0]
    print(f"   ✅ Found {count} bookings in database")
    
    # Check if tables exist
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print(f"   ✅ Tables in database: {[table[0] for table in tables]}")
    
    cursor.close()
    connection.close()
    print("   ✅ Connection closed successfully")
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")

print("\n" + "=" * 60)
print("Test Complete!")
print("=" * 60)