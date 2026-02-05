#!/usr/bin/env python3
"""
GreenMove VRMS Database Setup Script
Run this to create and populate both databases
"""

import mysql.connector
from mysql.connector import Error
import sys

def setup_databases():
    """Setup both databases for GreenMove VRMS"""
    
    # Get MySQL credentials
    print("=" * 60)
    print("GreenMove VRMS - Database Setup")
    print("=" * 60)
    print()
    
    mysql_user = input("MySQL Username [root]: ").strip() or "root"
    mysql_password = input("MySQL Password: ").strip()
    mysql_host = input("MySQL Host [localhost]: ").strip() or "localhost"
    mysql_port = input("MySQL Port [3306]: ").strip() or "3306"
    
    print()
    print("Setting up databases...")
    print()
    
    try:
        # Connect to MySQL server (without specifying a database)
        connection = mysql.connector.connect(
            host=mysql_host,
            port=mysql_port,
            user=mysql_user,
            password=mysql_password,
            auth_plugin='mysql_native_password'
        )
        
        cursor = connection.cursor()
        
        # Read and execute customer database SQL
        print("1. Setting up Customer Database (greenmove_vrms)...")
        with open('database_and_table.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
            
        # Split and execute statements
        statements = sql_script.split(';')
        for statement in statements:
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                except Error as e:
                    if "already exists" not in str(e):
                        print(f"   Warning: {e}")
        
        connection.commit()
        print("   ✓ Customer database created successfully!")
        print()
        
        # Read and execute vehicles database SQL
        print("2. Setting up Vehicles Database (greenmove_rentals)...")
        with open('vehiclelist.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Split statements (handle DELIMITER changes)
        sql_script = sql_script.replace('DELIMITER //', '').replace('DELIMITER ;', '')
        statements = sql_script.split(';')
        
        for statement in statements:
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    # Handle multi-statement procedures
                    if 'END //' in statement:
                        statement = statement.replace('END //', 'END')
                    cursor.execute(statement)
                except Error as e:
                    if "already exists" not in str(e):
                        print(f"   Warning: {e}")
        
        connection.commit()
        print("   ✓ Vehicles database created successfully!")
        print()
        
        # Verify setup
        print("3. Verifying database setup...")
        
        cursor.execute("USE greenmove_vrms")
        cursor.execute("SELECT COUNT(*) FROM customers")
        customer_count = cursor.fetchone()[0]
        print(f"   ✓ Found {customer_count} customers in greenmove_vrms")
        
        cursor.execute("USE greenmove_rentals")
        cursor.execute("SELECT COUNT(*) FROM vehicles")
        vehicle_count = cursor.fetchone()[0]
        print(f"   ✓ Found {vehicle_count} vehicles in greenmove_rentals")
        
        print()
        print("=" * 60)
        print("✓ DATABASE SETUP COMPLETE!")
        print("=" * 60)
        print()
        print("You can now:")
        print("1. Update app.py with your MySQL password")
        print("2. Run: python app.py")
        print("3. Access the application at: http://localhost:5000")
        print()
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"\n✗ Error: {e}")
        print()
        print("Common issues:")
        print("1. Make sure MySQL is running")
        print("2. Check your username and password")
        print("3. If you see 'caching_sha2_password' error, run:")
        print("   ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'your_password';")
        sys.exit(1)

if __name__ == "__main__":
    setup_databases()