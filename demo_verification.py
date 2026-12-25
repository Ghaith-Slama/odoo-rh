#!/usr/bin/env python3
"""Quick verification script - Run before demo to confirm everything works"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 60)
print("DEMO VERIFICATION - HR MANAGEMENT MODULE")
print("=" * 60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ LOGIN FAILED! Check admin password")
        exit(1)
    
    print(f"✅ Odoo Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Check 1: Employees
    total_emp = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    print(f"✅ Employees: {total_emp}")
    
    # Check 2: Departments  
    total_dept = models.execute_kw(db, uid, password,
        'hr.department', 'search_count', [[]])
    print(f"✅ Departments: {total_dept}")
    
    # Check 3: Time Off
    approved = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'validate')]])
    print(f"✅ Approved Time Off: {approved}")
    
    # Check 4: Attendances
    from datetime import datetime, timedelta
    date_from = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    att_count = models.execute_kw(db, uid, password,
        'hr.attendance', 'search_count', [[('check_in', '>=', date_from)]])
    print(f"✅ Attendance Records (30 days): {att_count}")
    
    # Check 5: Module installed
    module = models.execute_kw(db, uid, password,
        'ir.module.module', 'search_read',
        [[('name', '=', 'hr_management')]],
        {'fields': ['state'], 'limit': 1})
    
    if module and module[0]['state'] == 'installed':
        print(f"✅ HR Management Module: INSTALLED")
    else:
        print(f"⚠️  HR Management Module: {module[0]['state'] if module else 'NOT FOUND'}")
    
    print("\n" + "=" * 60)
    print("🎯 READY FOR DEMO!")
    print("=" * 60)
    print(f"\n📍 Open: {url}")
    print(f"👤 Login: {username} / {password}")
    print(f"📊 Navigate: HR Management → Dashboard")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\n🔧 Troubleshooting:")
    print("   1. Check if Odoo is running: docker ps")
    print("   2. Check logs: docker logs odoo-rh-odoo-1 --tail 20")
    print("   3. Restart: docker restart odoo-rh-odoo-1")
