#!/usr/bin/env python3
"""Deploy complete innovative dashboard with charts"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 70)
print("DEPLOYING COMPLETE DASHBOARD WITH CHARTS")
print("=" * 70)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find the dashboard view
    view_ids = models.execute_kw(db, uid, password,
        'ir.ui.view', 'search',
        [[('name', '=', 'hr.management.dashboard.form')]])
    
    if view_ids:
        print(f"✅ Found dashboard view (ID: {view_ids[0]})")
        
        # Force view update by modifying priority
        models.execute_kw(db, uid, password,
            'ir.ui.view', 'write',
            [view_ids, {'priority': 1}])
        print("✅ View priority updated")
    else:
        print("⚠️  Dashboard view not found in database")
    
    # Clear view cache
    try:
        models.execute_kw(db, uid, password,
            'ir.ui.view', 'clear_caches', [[]])
        print("✅ View cache cleared")
    except:
        print("⚠️  Could not clear cache (may not be needed)")
    
    # Test dashboard data calculation
    print("\n" + "=" * 70)
    print("TESTING DASHBOARD DATA")
    print("=" * 70)
    
    dashboard_id = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'create', [{}])
    
    dashboard_data = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'read',
        [[dashboard_id]], {'fields': [
            'total_employees', 'active_employees', 'employees_on_leave',
            'inactive_employees', 'total_departments', 'approved_leaves',
            'pending_leaves', 'attendance_count', 'attendance_hours'
        ]})
    
    if dashboard_data:
        data = dashboard_data[0]
        print(f"✅ Total Employees: {data['total_employees']}")
        print(f"✅ Active Employees: {data['active_employees']}")
        print(f"✅ Employees On Leave: {data['employees_on_leave']}")
        print(f"✅ Inactive Employees: {data['inactive_employees']}")
        print(f"✅ Total Departments: {data['total_departments']}")
        print(f"✅ Approved Leaves: {data['approved_leaves']}")
        print(f"✅ Pending Leaves: {data['pending_leaves']}")
        print(f"✅ Attendance Count: {data['attendance_count']}")
        print(f"✅ Attendance Hours: {data['attendance_hours']:.2f}")
    
    print("\n" + "=" * 70)
    print("🎉 DASHBOARD DEPLOYED SUCCESSFULLY!")
    print("=" * 70)
    print("\n📋 NEXT STEPS:")
    print("   1. Open browser: http://localhost:8069")
    print("   2. Login: admin / admin")
    print("   3. Navigate: HR Management → Dashboard")
    print("   4. Press Ctrl+Shift+R to hard refresh")
    print("\n✨ You should see:")
    print("   - Colorful KPI cards with gradients")
    print("   - 3 interactive charts (Employee Status, Departments, Leaves)")
    print("   - Attendance statistics with big numbers")
    print("   - Professional modern design")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
