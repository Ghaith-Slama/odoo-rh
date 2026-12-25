#!/usr/bin/env python3
"""Test if dashboard loads data correctly"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🧪 Testing dashboard data loading...")
print("=" * 60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Test creating dashboard (triggers default_get)
    print("\n📊 Creating dashboard record (this triggers default_get)...")
    dashboard_id = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'create',
        [{}])
    
    print(f"✅ Dashboard created: ID {dashboard_id}")
    
    # Read the values
    dashboard = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'read',
        [[dashboard_id]],
        {'fields': ['total_employees', 'total_departments', 'attendance_count', 'attendance_hours']})[0]
    
    print(f"\n📈 Dashboard Values:")
    print(f"   Total Employees: {dashboard['total_employees']}")
    print(f"   Total Departments: {dashboard['total_departments']}")
    print(f"   Attendance Count: {dashboard['attendance_count']}")
    print(f"   Attendance Hours: {dashboard['attendance_hours']:.2f}h")
    
    if dashboard['total_employees'] > 0:
        print("\n✅✅✅ SUCCESS! Data is loading correctly!")
        print("\n🌐 NOW IN BROWSER:")
        print("   1. REFRESH page (F5)")
        print("   2. Click: HR Management → Dashboard")
        print("   3. Should show:")
        print(f"      - Employees: {dashboard['total_employees']}")
        print(f"      - Departments: {dashboard['total_departments']}")
        print(f"      - Attendance: {dashboard['attendance_count']} records, {dashboard['attendance_hours']:.1f}h")
    else:
        print("\n⚠️  WARNING: Data still showing 0")
        print("   Check if default_get() is being called")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
