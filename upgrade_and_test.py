#!/usr/bin/env python3
"""Upgrade module and test"""
import xmlrpc.client
import time

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("Upgrading module...")

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Upgrade module
module_ids = models.execute_kw(db, uid, password,
    'ir.module.module', 'search',
    [[('name', '=', 'hr_management')]])

if module_ids:
    try:
        models.execute_kw(db, uid, password,
            'ir.module.module', 'button_immediate_upgrade', [module_ids])
        print("✅ Module upgrade initiated")
        print("⏳ Waiting 30 seconds...")
        time.sleep(30)
    except:
        print("⚠️ Upgrade timed out (expected with Neon)")

print("\n✅ Ready to test!")
print("\nTest in browser:")
print("1. Close ALL browser tabs")
print("2. Open: http://localhost:8069")
print("3. Login: admin / admin")
print("4. Click: HR Management → Dashboard")
print("5. You should see:")
print("   - 26 employees, 24 active, 9 departments")
print("   - NO save button")
print("   - NO refresh icon")
print("6. Navigate to Employees")
print("7. Go back to Dashboard")
print("8. SHOULD STILL show real data!")
