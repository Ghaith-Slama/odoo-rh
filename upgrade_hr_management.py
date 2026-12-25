#!/usr/bin/env python3
"""Upgrade HR Management Module"""
import xmlrpc.client
import time

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("⏳ Waiting for Odoo to restart (40 seconds)...")
time.sleep(40)

print("\n🔄 UPGRADING HR MANAGEMENT MODULE...")
print("=" * 70)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print("✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find the module
    print("\n🔍 Finding HR Management module...")
    module = models.execute_kw(db, uid, password,
        'ir.module.module', 'search_read',
        [[('name', '=', 'hr_management')]],
        {'fields': ['id', 'name', 'state'], 'limit': 1}
    )
    
    if not module:
        print("❌ Module not found")
        exit(1)
    
    module_id = module[0]['id']
    state = module[0]['state']
    print(f"   ✅ Module found: ID {module_id}, State: {state}")
    
    if state == 'installed':
        print("\n🔄 Upgrading module...")
        models.execute_kw(db, uid, password,
            'ir.module.module', 'button_immediate_upgrade',
            [[module_id]]
        )
        print("   ✅ Upgrade initiated!")
        
        print("\n⏳ Waiting for upgrade to complete (20 seconds)...")
        time.sleep(20)
        
        print("\n" + "=" * 70)
        print("🎉 MODULE UPGRADED!")
        print("=" * 70)
        print("\n🎯 NOW:")
        print("   1. Refresh browser (Ctrl+Shift+R)")
        print("   2. Go to: http://localhost:8069/hr_management/dashboard")
        print("   3. Dashboard should load perfectly!")
        print("\n   OR click: HR Management → Dashboard")
        print("\n✨ Controller is now active! 🚀")
    else:
        print(f"\n⚠️ Module state is '{state}', not 'installed'")
        print("   Please install the module first from Apps menu")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
