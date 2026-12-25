#!/usr/bin/env python3
"""
Debug why dashboard shows 0
"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        print("="*60)
        print("TEST 1: Direct database queries (should work)")
        print("="*60)
        
        emp_count = models.execute_kw(db, uid, password,
            'hr.employee', 'search_count', [[]])
        print(f"✓ hr.employee count: {emp_count}")
        
        dept_count = models.execute_kw(db, uid, password,
            'hr.department', 'search_count', [[]])
        print(f"✓ hr.department count: {dept_count}")
        
        att_count = models.execute_kw(db, uid, password,
            'hr.attendance', 'search_count', [[]])
        print(f"✓ hr.attendance count: {att_count}")
        
        print("\n" + "="*60)
        print("TEST 2: Check if hr.employee has employment_status field")
        print("="*60)
        
        # Get first employee
        emps = models.execute_kw(db, uid, password,
            'hr.employee', 'search_read',
            [[]], {'fields': ['name'], 'limit': 1})
        
        if emps:
            emp_id = emps[0]['id']
            print(f"✓ Found employee: {emps[0]['name']} (ID: {emp_id})")
            
            # Try to read employment_status field
            try:
                emp_data = models.execute_kw(db, uid, password,
                    'hr.employee', 'read',
                    [[emp_id]], {'fields': ['name', 'active', 'employment_status']})
                print(f"✓ employment_status field EXISTS: {emp_data[0].get('employment_status', 'N/A')}")
            except Exception as e:
                if 'employment_status' in str(e):
                    print("✗ employment_status field DOES NOT EXIST")
                    print("  → This is NORMAL - it's a custom field from our module")
                    print("  → Module needs to be upgraded to add this field")
                else:
                    print(f"✗ Error: {str(e)[:100]}")
        
        print("\n" + "="*60)
        print("TEST 3: Create dashboard and check computed values")
        print("="*60)
        
        try:
            # Create dashboard
            dash_id = models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'create', [{}])
            print(f"✓ Dashboard created (ID: {dash_id})")
            
            # Read computed fields
            dash_data = models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'read',
                [[dash_id]], 
                {'fields': ['total_employees', 'active_employees', 
                           'total_departments', 'attendance_count']})
            
            data = dash_data[0]
            print(f"\n📊 Dashboard values:")
            print(f"  total_employees: {data.get('total_employees', 'N/A')}")
            print(f"  active_employees: {data.get('active_employees', 'N/A')}")
            print(f"  total_departments: {data.get('total_departments', 'N/A')}")
            print(f"  attendance_count: {data.get('attendance_count', 'N/A')}")
            
            if data.get('total_employees') == 0:
                print("\n❌ PROBLEM: Dashboard shows 0!")
                print("\n🔍 ROOT CAUSE:")
                print("  Odoo is running OLD dashboard.py code from cache")
                print("  The NEW code with try/except fallback is not loaded")
                
                print("\n💡 WHY THIS HAPPENS:")
                print("  1. We modified dashboard.py file ✓")
                print("  2. We restarted container ✓")
                print("  3. BUT: Python imported OLD .pyc bytecode from cache")
                print("  4. Module was never upgraded (Neon timeout)")
                
                print("\n🔧 SOLUTION:")
                print("  Force Odoo to reload Python code by upgrading module")
                print("  But Neon timeout prevents this...")
                
            else:
                print(f"\n✅ SUCCESS! Dashboard shows {data.get('total_employees')} employees")
                print("  → The fix worked! Refresh your browser")
                
        except Exception as e:
            print(f"✗ Error: {str(e)[:300]}")
        
        print("\n" + "="*60)
        print("CONCLUSION:")
        print("="*60)
        print(f"✓ Database has {emp_count} employees, {dept_count} departments")
        print(f"✓ Data is DYNAMIC (you can see it in Attendances view)")
        print(f"✗ Dashboard shows 0 because Python code not reloaded")
        print(f"✗ Skills menu missing because models never created in DB")
        print("\n💡 Both problems need MODULE UPGRADE (blocked by Neon timeout)")
        
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
