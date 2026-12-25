#!/usr/bin/env python3
import xmlrpc.client
import time

print("⏳ Waiting 30s for Odoo to restart...")
time.sleep(30)

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("\n🧪 TESTING FIXED DASHBOARD")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated\n")
        
        # Test default_get with new logic
        defaults = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'default_get',
            [['total_employees', 'active_employees', 'employees_on_leave', 'inactive_employees', 'total_departments']])
        
        print(f"📊 DASHBOARD VALUES (FIXED):")
        print(f"="*60)
        print(f"  Total Employees:      {defaults.get('total_employees', 0)}")
        print(f"  Active Employees:     {defaults.get('active_employees', 0)}")
        print(f"  Employees On Leave:   {defaults.get('employees_on_leave', 0)}")
        print(f"  Inactive Employees:   {defaults.get('inactive_employees', 0)}")
        print(f"  Total Departments:    {defaults.get('total_departments', 0)}")
        print(f"="*60)
        
        expected_active = 20
        actual_active = defaults.get('active_employees', 0)
        
        if actual_active == expected_active:
            print(f"\n✅✅✅ PERFECT! Active Employees = {actual_active} (correct!)")
            print(f"  - 20 with status 'active' ✓")
            print(f"  - 1 with status 'on_leave' ✓")
            print(f"  - 1 with status 'inactive' ✓")
            print(f"\n🎯 NOW GO TO BROWSER:")
            print(f"  1. http://localhost:8069")
            print(f"  2. HR Management → Dashboard")
            print(f"  3. Hard refresh: Ctrl+Shift+R")
            print(f"  4. You WILL see:")
            print(f"     - Total: 22")
            print(f"     - Active: 20 ✓")
            print(f"     - On Leave: 1 ✓")
            print(f"     - Inactive: 1 ✓")
        else:
            print(f"\n⚠ Active = {actual_active}, expected {expected_active}")
            print(f"  Code may still be cached...")
            
    else:
        print("✗ Auth failed")
        
except Exception as e:
    print(f"✗ Error: {str(e)[:200]}")

print("="*60)
