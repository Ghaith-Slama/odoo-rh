#!/usr/bin/env python3
import xmlrpc.client
import time

print("⏳ Waiting 30s for Odoo to start...")
time.sleep(30)

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Connected\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Create dashboard
        dash_id = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'create', [{}])
        print(f"✓ Dashboard created (ID: {dash_id})\n")
        
        # Read values
        data = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'read',
            [[dash_id]], 
            {'fields': ['total_employees', 'active_employees', 'total_departments']})[0]
        
        print(f"📊 VALUES:")
        print(f"  Total Employees: {data['total_employees']}")
        print(f"  Active Employees: {data['active_employees']}")
        print(f"  Total Departments: {data['total_departments']}")
        
        if data['total_employees'] > 0:
            print(f"\n✅ IT WORKS! Now go to browser:")
            print(f"  1. http://localhost:8069")
            print(f"  2. Close ALL tabs")
            print(f"  3. Reopen and login")
            print(f"  4. HR Management → Dashboard")
        else:
            print(f"\n❌ STILL 0 - Critical issue with Odoo Python execution")
        
except Exception as e:
    print(f"✗ Error: {e}")
