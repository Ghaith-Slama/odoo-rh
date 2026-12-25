#!/usr/bin/env python3
import xmlrpc.client
import time

print("⏳ Waiting 45 seconds for Odoo...")
time.sleep(45)

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("\n🧪 FINAL TEST - New default_get() approach")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated\n")
        
        # Test default_get
        print("Testing default_get()...")
        defaults = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'default_get',
            [['total_employees', 'active_employees', 'total_departments']])
        
        print(f"\n📊 DEFAULT VALUES:")
        print(f"  Total Employees: {defaults.get('total_employees', 'NOT SET')}")
        print(f"  Active Employees: {defaults.get('active_employees', 'NOT SET')}")
        print(f"  Total Departments: {defaults.get('total_departments', 'NOT SET')}")
        
        if defaults.get('total_employees', 0) > 0:
            print(f"\n✅✅✅ SUCCESS! default_get() works!")
            print(f"\n🎯 NOW DO THIS:")
            print(f"  1. Close ALL browser tabs completely")
            print(f"  2. Reopen: http://localhost:8069")
            print(f"  3. Login")
            print(f"  4. Go to: HR Management → Dashboard")
            print(f"  5. You WILL see: {defaults['total_employees']} employees!")
        else:
            print(f"\n❌ default_get() returned 0")
            print(f"   This is a critical Odoo configuration issue")
            
    else:
        print("✗ Auth failed")
        
except Exception as e:
    print(f"✗ Error: {str(e)[:200]}")

print("="*60)
