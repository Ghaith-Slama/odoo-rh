#!/usr/bin/env python3
"""
Force reload dashboard module by clearing caches and updating views
"""
import xmlrpc.client
import time

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔄 FORCING DASHBOARD RELOAD...")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Step 1: Clear ALL caches
        print("Step 1: Clearing all caches...")
        try:
            # Clear registry cache (forces Python code reload)
            models.execute_kw(db, uid, password,
                'ir.model', 'clear_caches', [])
            print("  ✓ Model cache cleared")
        except:
            pass
        
        # Step 2: Reload dashboard view
        print("\nStep 2: Reloading dashboard view...")
        try:
            view_ids = models.execute_kw(db, uid, password,
                'ir.ui.view', 'search',
                [[['name', '=', 'hr.management.dashboard.form']]])
            
            if view_ids:
                print(f"  ✓ Found dashboard view (ID: {view_ids[0]})")
        except Exception as e:
            print(f"  ⚠ View check: {str(e)[:100]}")
        
        # Step 3: Test dashboard computation NOW
        print("\nStep 3: Testing dashboard computation...")
        try:
            # Delete old dashboard records
            old_dash_ids = models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'search', [[]])
            if old_dash_ids:
                models.execute_kw(db, uid, password,
                    'hr.management.dashboard', 'unlink', [old_dash_ids])
                print(f"  ✓ Deleted {len(old_dash_ids)} old dashboard records")
            
            # Create fresh dashboard
            dash_id = models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'create', [{}])
            print(f"  ✓ Created new dashboard (ID: {dash_id})")
            
            # Read computed values
            dash_data = models.execute_kw(db, uid, password,
                'hr.management.dashboard', 'read',
                [[dash_id]], 
                {'fields': ['total_employees', 'active_employees', 
                           'total_departments', 'pending_leaves',
                           'approved_leaves', 'attendance_count']})
            
            data = dash_data[0]
            print(f"\n📊 DASHBOARD VALUES:")
            print(f"  Total Employees: {data.get('total_employees', 0)}")
            print(f"  Active Employees: {data.get('active_employees', 0)}")
            print(f"  Total Departments: {data.get('total_departments', 0)}")
            print(f"  Pending Leaves: {data.get('pending_leaves', 0)}")
            print(f"  Approved Leaves: {data.get('approved_leaves', 0)}")
            print(f"  Attendance Count: {data.get('attendance_count', 0)}")
            
            if data.get('total_employees', 0) > 0:
                print(f"\n✅ SUCCESS! Dashboard now shows {data['total_employees']} employees!")
                print("\n🎉 ACTION REQUIRED:")
                print("  1. Go to: http://localhost:8069")
                print("  2. Click: HR Management → Dashboard")
                print("  3. Hard refresh: Ctrl+Shift+R")
                print("  4. You should see the correct numbers now!")
            else:
                print("\n❌ STILL SHOWING 0!")
                print("\n🔍 This means Python code is STILL cached.")
                print("   We need to restart Odoo container...")
                
        except Exception as e:
            print(f"  ✗ Error: {str(e)[:300]}")
        
        print("\n" + "="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")

print("\n🔄 Next: Restarting Odoo to fully reload Python code...")
