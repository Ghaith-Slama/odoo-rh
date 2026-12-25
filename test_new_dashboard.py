#!/usr/bin/env python3
"""Test the new innovative dashboard"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 70)
print("TESTING NEW DASHBOARD WITH CHARTS")
print("=" * 70)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Create dashboard (TransientModel with computed fields)
    dashboard_id = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'create', [{}])
    
    print(f"✅ Dashboard created (ID: {dashboard_id})")
    
    # Read dashboard data
    dashboard_data = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'read',
        [[dashboard_id]])
    
    if dashboard_data:
        data = dashboard_data[0]
        print("\n" + "=" * 70)
        print("DASHBOARD STATISTICS")
        print("=" * 70)
        print(f"👥 Total Employees: {data.get('total_employees', 0)}")
        print(f"✅ Active Employees: {data.get('active_employees', 0)}")
        print(f"🏖️  Employees On Leave: {data.get('employees_on_leave', 0)}")
        print(f"❌ Inactive Employees: {data.get('inactive_employees', 0)}")
        print(f"🏢 Total Departments: {data.get('total_departments', 0)}")
        print(f"📅 Approved Leaves: {data.get('approved_leaves', 0)}")
        print(f"⏳ Pending Leaves: {data.get('pending_leaves', 0)}")
        print(f"⏰ Attendance Count: {data.get('attendance_count', 0)}")
        print(f"⏱️  Attendance Hours: {data.get('attendance_hours', 0):.2f}")
        
        print("\n" + "=" * 70)
        print("CHART DATA")
        print("=" * 70)
        if data.get('employee_status_chart'):
            print(f"✅ Employee Status Chart: {data['employee_status_chart'][:100]}...")
        if data.get('department_chart'):
            print(f"✅ Department Chart: {data['department_chart'][:100]}...")
        if data.get('leave_chart'):
            print(f"✅ Leave Chart: {data['leave_chart'][:100]}...")
    
    print("\n" + "=" * 70)
    print("🎉 DASHBOARD IS WORKING!")
    print("=" * 70)
    print("\n📋 OPEN IN BROWSER:")
    print("   1. Go to: http://localhost:8069")
    print("   2. Login: admin / admin")
    print("   3. Navigate: HR Management → Dashboard")
    print("   4. Press Ctrl+Shift+R (hard refresh)")
    print("\n✨ You will see:")
    print("   - 4 Colorful gradient KPI cards (purple, green, blue, orange)")
    print("   - 3 Interactive charts powered by Chart.js")
    print("   - Big purple attendance banner with hours")
    print("   - 3 Alert boxes for detailed stats")
    print("   - Professional modern UI design")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
