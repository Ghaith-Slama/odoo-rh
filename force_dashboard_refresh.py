#!/usr/bin/env python3
"""
Force complete dashboard refresh
"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔄 FORCING COMPLETE DASHBOARD REFRESH...")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Step 1: Delete ALL existing dashboard records
        print("Step 1: Cleaning old dashboard records...")
        old_ids = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'search', [[]])
        
        if old_ids:
            models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'unlink', [old_ids])
            print(f"  ✓ Deleted {len(old_ids)} old records\n")
        else:
            print("  ✓ No old records to delete\n")
        
        # Step 2: Verify employee count (direct query)
        print("Step 2: Verifying database has data...")
        emp_count = models.execute_kw(db, uid, password,
            'hr.employee', 'search_count', [[]])
        dept_count = models.execute_kw(db, uid, password,
            'hr.department', 'search_count', [[]])
        
        print(f"  ✓ Database has {emp_count} employees")
        print(f"  ✓ Database has {dept_count} departments\n")
        
        # Step 3: Get the dashboard action URL
        print("Step 3: Finding dashboard action...")
        action_ids = models.execute_kw(db, uid, password,
            'ir.actions.act_window', 'search',
            [[['name', '=', 'Dashboard']]])
        
        if action_ids:
            action_data = models.execute_kw(db, uid, password,
                'ir.actions.act_window', 'read',
                [action_ids], {'fields': ['id', 'name', 'res_model']})
            print(f"  ✓ Dashboard action found (ID: {action_data[0]['id']})")
            print(f"  ✓ Model: {action_data[0]['res_model']}\n")
        
        # Step 4: Check the view
        print("Step 4: Checking dashboard view...")
        view_ids = models.execute_kw(db, uid, password,
            'ir.ui.view', 'search',
            [[['model', '=', 'hr.management.dashboard'], ['type', '=', 'form']]])
        
        if view_ids:
            print(f"  ✓ Dashboard view exists (ID: {view_ids[0]})\n")
        
        # Step 5: Create a fresh dashboard and read it
        print("Step 5: Creating fresh dashboard record...")
        new_id = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'create', [{}])
        
        print(f"  ✓ Created dashboard (ID: {new_id})\n")
        
        # Read the fresh values
        print("Step 6: Reading computed values...")
        dash_data = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'read',
            [[new_id]], 
            {'fields': ['total_employees', 'active_employees', 
                       'total_departments', 'employees_on_leave',
                       'inactive_employees', 'pending_leaves', 
                       'approved_leaves']})
        
        data = dash_data[0]
        
        print("\n📊 COMPUTED VALUES:")
        print(f"  Total Employees: {data.get('total_employees', 0)}")
        print(f"  Active Employees: {data.get('active_employees', 0)}")
        print(f"  Employees On Leave: {data.get('employees_on_leave', 0)}")
        print(f"  Inactive Employees: {data.get('inactive_employees', 0)}")
        print(f"  Total Departments: {data.get('total_departments', 0)}")
        print(f"  Pending Leaves: {data.get('pending_leaves', 0)}")
        print(f"  Approved Leaves: {data.get('approved_leaves', 0)}")
        
        print("\n" + "="*60)
        
        if data.get('total_employees', 0) == 0:
            print("❌ STILL ZERO! Python code is NOT being executed!")
            print("\n🔧 DRASTIC SOLUTION NEEDED:")
            print("  The _compute_statistics() function is not running")
            print("  OR it's running but returning 0")
            print("\n  Let me check the actual Python code...")
            
        else:
            print(f"✅ Dashboard computes correctly: {data['total_employees']} employees!")
            print("\n🎯 BROWSER ISSUE:")
            print("  The backend works but browser shows old data")
            print("\n💡 SOLUTIONS:")
            print("  1. Close ALL browser tabs")
            print("  2. Clear browser cache completely")
            print("  3. Reopen http://localhost:8069")
            print("  4. Login again")
            print("  5. Go to HR Management → Dashboard")
            print("\n  OR:")
            print("  - Try different browser (Chrome/Firefox/Edge)")
            print("  - Try incognito/private mode")
        
        print("="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
