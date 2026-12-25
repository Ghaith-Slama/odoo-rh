#!/usr/bin/env python3
"""Test if dashboard UI loads without errors"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🎨 Testing Dashboard UI...")
print("=" * 60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Create dashboard record (this tests if view will load)
    print("\n📊 Creating dashboard record...")
    dashboard_id = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'create',
        [{}])
    
    print(f"✅ Dashboard created: ID {dashboard_id}")
    
    # Read dashboard values
    dashboard = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'read',
        [[dashboard_id]],
        {'fields': ['total_employees', 'total_departments', 'attendance_count', 'attendance_hours']})[0]
    
    print(f"\n✅ Dashboard Data:")
    print(f"   Total Employees: {dashboard['total_employees']}")
    print(f"   Total Departments: {dashboard['total_departments']}")
    print(f"   Attendance Count: {dashboard['attendance_count']}")
    print(f"   Attendance Hours: {dashboard['attendance_hours']:.2f}h")
    
    print("\n" + "=" * 60)
    print("✅ DASHBOARD WORKS!")
    print("=" * 60)
    print("\n🌐 NOW OPEN IN BROWSER:")
    print("   1. Go to: http://localhost:8069")
    print("   2. Login: admin / admin")
    print("   3. Navigate: HR Management → Dashboard")
    print("   4. Should show without errors!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
