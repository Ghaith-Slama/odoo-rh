#!/usr/bin/env python3
"""Complete fix for HR Management system"""
import xmlrpc.client
import time

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("COMPLETE HR MANAGEMENT SYSTEM FIX")
print("=" * 80)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Step 1: Update dashboard menu action
    print("\n" + "=" * 80)
    print("STEP 1: Updating Dashboard Menu")
    print("=" * 80)
    
    # Find dashboard menu
    menu_ids = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id.name', '=', 'HR Management')]])
    
    if menu_ids:
        print(f"✅ Found Dashboard menu (ID: {menu_ids[0]})")
        
        # Update to use server action
        action_ids = models.execute_kw(db, uid, password,
            'ir.actions.server', 'search',
            [[('name', '=', 'Open Dashboard')]])
        
        if action_ids:
            models.execute_kw(db, uid, password,
                'ir.ui.menu', 'write',
                [[menu_ids[0]], {'action': f'ir.actions.server,{action_ids[0]}'}])
            print("✅ Dashboard menu updated to use server action")
    
    # Step 2: Get/Create Dashboard and refresh
    print("\n" + "=" * 80)
    print("STEP 2: Creating/Updating Dashboard")
    print("=" * 80)
    
    dash_ids = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'search', [[]])
    
    if dash_ids:
        dashboard_id = dash_ids[0]
        print(f"✅ Found dashboard (ID: {dashboard_id})")
    else:
        dashboard_id = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'create',
            [{'name': 'HR Management Dashboard'}])
        print(f"✅ Created dashboard (ID: {dashboard_id})")
    
    # Refresh dashboard data
    print("📊 Refreshing dashboard data...")
    models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'action_refresh_data', [[dashboard_id]])
    
    # Verify data
    dash_data = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'read',
        [[dashboard_id]], {'fields': [
            'total_employees', 'active_employees', 'total_departments',
            'approved_leaves', 'attendance_count', 'attendance_hours'
        ]})[0]
    
    print(f"✅ Dashboard data:")
    print(f"   - Total Employees: {dash_data['total_employees']}")
    print(f"   - Active Employees: {dash_data['active_employees']}")
    print(f"   - Departments: {dash_data['total_departments']}")
    print(f"   - Approved Leaves: {dash_data['approved_leaves']}")
    print(f"   - Attendance Count: {dash_data['attendance_count']}")
    print(f"   - Hours Worked: {dash_data['attendance_hours']:.2f}")
    
    # Step 3: Check all menus
    print("\n" + "=" * 80)
    print("STEP 3: Verifying All Menus")
    print("=" * 80)
    
    menu_names = [
        'Dashboard', 'Employees', 'Departments', 'Contracts',
        'Time Off', 'Attendances', 'Skills', 'Projects', 'Assignments'
    ]
    
    for menu_name in menu_names:
        menu_ids = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search',
            [[('name', '=', menu_name)]], {'limit': 1})
        
        if menu_ids:
            print(f"✅ {menu_name} menu exists")
        else:
            print(f"⚠️  {menu_name} menu NOT FOUND")
    
    print("\n" + "=" * 80)
    print("🎉 FIX COMPLETE!")
    print("=" * 80)
    
    print("\n📋 NEXT STEPS:")
    print("   1. RESTART ODOO: docker restart odoo-rh-odoo-1")
    print("   2. Wait 40 seconds")
    print("   3. Open: http://localhost:8069")
    print("   4. Login: admin / admin")
    print("   5. Navigate: HR Management → Dashboard")
    print("   6. You should see:")
    print(f"      - {dash_data['total_employees']} Total Employees")
    print(f"      - {dash_data['active_employees']} Active Employees")
    print(f"      - {dash_data['total_departments']} Departments")
    print(f"      - {dash_data['approved_leaves']} Approved Leaves")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
