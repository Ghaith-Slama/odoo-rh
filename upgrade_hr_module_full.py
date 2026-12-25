#!/usr/bin/env python3
"""Upgrade HR Management module to create dashboard table"""
import xmlrpc.client
import time

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("UPGRADING HR MANAGEMENT MODULE")
print("=" * 80)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find the module
    module_ids = models.execute_kw(db, uid, password,
        'ir.module.module', 'search',
        [[('name', '=', 'hr_management')]])
    
    if not module_ids:
        print("❌ HR Management module not found!")
        exit(1)
    
    module = models.execute_kw(db, uid, password,
        'ir.module.module', 'read',
        [module_ids], {'fields': ['name', 'state']})[0]
    
    print(f"✅ Found module: {module['name']} (state: {module['state']})")
    
    if module['state'] != 'installed':
        print(f"⚠️  Module state is '{module['state']}', installing...")
        models.execute_kw(db, uid, password,
            'ir.module.module', 'button_immediate_install', [module_ids])
        print("✅ Module installed!")
    else:
        print("📦 Upgrading module...")
        
        # Button upgrade
        models.execute_kw(db, uid, password,
            'ir.module.module', 'button_immediate_upgrade', [module_ids])
        
        print("✅ Module upgrade initiated!")
        print("⏳ Waiting for upgrade to complete...")
        time.sleep(5)
    
    print("\n" + "=" * 80)
    print("VERIFYING MODULE STATE")
    print("=" * 80)
    
    module = models.execute_kw(db, uid, password,
        'ir.module.module', 'read',
        [module_ids], {'fields': ['name', 'state']})[0]
    
    print(f"Module state: {module['state']}")
    
    if module['state'] == 'installed':
        print("✅ Module is installed and ready!")
    else:
        print(f"⚠️  Module state: {module['state']}")
    
    print("\n" + "=" * 80)
    print("🎉 UPGRADE COMPLETE!")
    print("=" * 80)
    print("\nNext step: Run deployment script")
    print("Command: python deploy_complete_hr_system.py")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
