#!/usr/bin/env python3
"""
Test dashboard statistics
"""
import xmlrpc.client
import time

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("Waiting for Odoo to start...")
time.sleep(25)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Count employees directly
        print("="*60)
        print("RAW DATABASE COUNTS:")
        print("="*60)
        
        emp_total = models.execute_kw(db, uid, password,
            'hr.employee', 'search_count', [[]])
        print(f"Total Employees: {emp_total}")
        
        emp_active = models.execute_kw(db, uid, password,
            'hr.employee', 'search_count', [[('active', '=', True)]])
        print(f"Active Employees: {emp_active}")
        
        dept_total = models.execute_kw(db, uid, password,
            'hr.department', 'search_count', [[]])
        print(f"Total Departments: {dept_total}")
        
        # Check if employment_status field exists on hr.employee
        print("\n" + "="*60)
        print("CHECKING EMPLOYMENT_STATUS FIELD:")
        print("="*60)
        
        try:
            fields = models.execute_kw(db, uid, password,
                'hr.employee', 'fields_get', [['employment_status']])
            
            if 'employment_status' in fields:
                print("✓ employment_status field EXISTS")
                
                # Count by employment_status
                active_status = models.execute_kw(db, uid, password,
                    'hr.employee', 'search_count', 
                    [[('employment_status', '=', 'active')]])
                print(f"  - active status: {active_status}")
            else:
                print("✗ employment_status field DOES NOT EXIST")
                print("  → Dashboard will use fallback (active=True)")
        except Exception as e:
            print(f"✗ Error checking field: {str(e)[:100]}")
        
        # Now test dashboard computation
        print("\n" + "="*60)
        print("CREATING DASHBOARD RECORD:")
        print("="*60)
        
        try:
            dashboard_id = models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'create', [{}])
            print(f"✓ Dashboard created (ID: {dashboard_id})")
            
            # Read the computed values
            dashboard_data = models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'read',
                [[dashboard_id]], 
                {'fields': ['total_employees', 'active_employees', 
                           'total_departments', 'pending_leaves', 
                           'approved_leaves', 'attendance_count']})
            
            print("\nDASHBOARD VALUES:")
            data = dashboard_data[0]
            print(f"  Total Employees: {data['total_employees']}")
            print(f"  Active Employees: {data['active_employees']}")
            print(f"  Total Departments: {data['total_departments']}")
            print(f"  Pending Leaves: {data['pending_leaves']}")
            print(f"  Approved Leaves: {data['approved_leaves']}")
            print(f"  Attendance Count: {data['attendance_count']}")
            
            if data['total_employees'] == 0:
                print("\n⚠ PROBLEM: Dashboard still shows 0!")
                print("  This means the Python code didn't reload.")
                print("\n💡 CAUSE:")
                print("  Odoo loaded the OLD dashboard.py from Python cache")
                print("\n🔧 SOLUTION NEEDED:")
                print("  Force complete module reload (but Neon timeout prevents it)")
            else:
                print(f"\n✓ SUCCESS! Dashboard shows {data['total_employees']} employees!")
                print("  → Refresh your browser to see the update")
                
        except Exception as e:
            print(f"✗ Error creating dashboard: {str(e)[:200]}")
        
        print("="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
