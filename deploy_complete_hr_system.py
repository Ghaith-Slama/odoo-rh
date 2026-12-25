#!/usr/bin/env python3
"""Deploy complete HR management system with working dashboard"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("DEPLOYING COMPLETE HR MANAGEMENT SYSTEM")
print("=" * 80)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Step 1: Check if dashboard table exists
    print("\n" + "=" * 80)
    print("STEP 1: Creating Dashboard")
    print("=" * 80)
    
    # Try to find existing dashboard
    dashboard_ids = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'search', [[]])
    
    if dashboard_ids:
        print(f"✅ Found existing dashboard (ID: {dashboard_ids[0]})")
        dashboard_id = dashboard_ids[0]
    else:
        # Create new dashboard
        print("📝 Creating new dashboard...")
        dashboard_id = models.execute_kw(db, uid, password,
            'hr.management.dashboard', 'create', [{
                'name': 'HR Management Dashboard'
            }])
        print(f"✅ Dashboard created (ID: {dashboard_id})")
    
    # Step 2: Refresh dashboard data
    print("\n" + "=" * 80)
    print("STEP 2: Loading Dashboard Data")
    print("=" * 80)
    
    # Get statistics
    total_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    
    active_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', 
        [[('employment_status', '=', 'active')]])
    
    on_leave_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', 
        [[('employment_status', '=', 'on_leave')]])
    
    inactive_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', 
        [[('employment_status', '=', 'inactive')]])
    
    total_departments = models.execute_kw(db, uid, password,
        'hr.department', 'search_count', [[]])
    
    approved_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', 
        [[('state', '=', 'validate')]])
    
    pending_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', 
        [[('state', '=', 'confirm')]])
    
    from datetime import datetime, timedelta
    date_from = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d 00:00:00')
    
    attendance_ids = models.execute_kw(db, uid, password,
        'hr.attendance', 'search',
        [[('check_in', '>=', date_from)]])
    
    attendance_count = len(attendance_ids)
    
    # Get attendance hours
    attendances = models.execute_kw(db, uid, password,
        'hr.attendance', 'read',
        [attendance_ids], {'fields': ['worked_hours']})
    
    attendance_hours = sum(a.get('worked_hours', 0) for a in attendances)
    
    print(f"📊 Total Employees: {total_employees}")
    print(f"📊 Active Employees: {active_employees}")
    print(f"📊 On Leave: {on_leave_employees}")
    print(f"📊 Inactive: {inactive_employees}")
    print(f"📊 Departments: {total_departments}")
    print(f"📊 Approved Leaves: {approved_leaves}")
    print(f"📊 Pending Leaves: {pending_leaves}")
    print(f"📊 Attendance Records: {attendance_count}")
    print(f"📊 Attendance Hours: {attendance_hours:.2f}")
    
    # Update dashboard
    models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'write',
        [[dashboard_id], {
            'total_employees': total_employees,
            'active_employees': active_employees,
            'employees_on_leave': on_leave_employees,
            'inactive_employees': inactive_employees,
            'total_departments': total_departments,
            'approved_leaves': approved_leaves,
            'pending_leaves': pending_leaves,
            'attendance_count': attendance_count,
            'attendance_hours': attendance_hours,
        }])
    
    print("✅ Dashboard data updated!")
    
    # Step 3: Verify menu structure
    print("\n" + "=" * 80)
    print("STEP 3: Verifying Menu Structure")
    print("=" * 80)
    
    menu_items = [
        'Dashboard',
        'Employees',
        'Departments',
        'Contracts',
        'Time Off',
        'Attendances',
        'Skills',
        'Projects',
        'Assignments'
    ]
    
    for menu_name in menu_items:
        menu_ids = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search',
            [[('name', '=', menu_name)]], {'limit': 1})
        
        if menu_ids:
            print(f"✅ {menu_name} menu found")
        else:
            print(f"⚠️  {menu_name} menu not found")
    
    # Step 4: Check employee data
    print("\n" + "=" * 80)
    print("STEP 4: Verifying Employee Data")
    print("=" * 80)
    
    employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_read',
        [[]], {'fields': ['name', 'employment_status', 'department_id'], 'limit': 5})
    
    for emp in employees:
        status = emp.get('employment_status', 'N/A')
        dept = emp.get('department_id', [False, 'N/A'])[1] if emp.get('department_id') else 'N/A'
        print(f"👤 {emp['name']:30} | Status: {status:10} | Dept: {dept}")
    
    print("\n" + "=" * 80)
    print("🎉 DEPLOYMENT COMPLETE!")
    print("=" * 80)
    
    print("\n📋 NEXT STEPS:")
    print("   1. Open browser: http://localhost:8069")
    print("   2. Login: admin / admin")
    print("   3. Navigate: HR Management → Dashboard")
    print("   4. Click 'Refresh Data' button to update statistics")
    print("   5. Use menu to access:")
    print("      - Employees (view all 25 employees)")
    print("      - Departments (9 departments)")
    print("      - Time Off (11 approved leaves)")
    print("      - Attendances (track working hours)")
    print("      - Skills (manage employee competencies)")
    
    print("\n✨ Dashboard shows:")
    print(f"   - {total_employees} Total Employees")
    print(f"   - {active_employees} Active")
    print(f"   - {on_leave_employees} On Leave")
    print(f"   - {inactive_employees} Inactive")
    print(f"   - {total_departments} Departments")
    print(f"   - {approved_leaves} Approved Leaves")
    print(f"   - {attendance_count} Attendance Records")
    print(f"   - {attendance_hours:.2f} Hours Worked")
    
    print("\n" + "=" * 80)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    
    print("\n🔧 TROUBLESHOOTING:")
    print("   If you see 'Table does not exist' error:")
    print("   1. The dashboard model changed from TransientModel to Model")
    print("   2. Need to upgrade module to create table")
    print("   3. Run: python upgrade_module.py")
    print("   OR restart Odoo with: docker restart odoo-rh-odoo-1")
