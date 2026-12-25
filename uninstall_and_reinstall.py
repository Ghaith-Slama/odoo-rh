#!/usr/bin/env python3
"""Uninstall HR Management module completely"""
import xmlrpc.client
import time

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔧 UNINSTALLING HR Management Module...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed - is Odoo running?")
        exit(1)
    
    print(f"✅ Connected as user {uid}")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find module
    module_ids = models.execute_kw(db, uid, password,
        'ir.module.module', 'search',
        [[('name', '=', 'hr_management')]]
    )
    
    if not module_ids:
        print("❌ Module not found")
        exit(1)
    
    print(f"✅ Found module ID: {module_ids[0]}")
    
    # Get current state
    module_data = models.execute_kw(db, uid, password,
        'ir.module.module', 'read',
        [module_ids], {'fields': ['state']}
    )
    
    print(f"📊 Current state: {module_data[0]['state']}")
    
    # Uninstall
    print("⏳ Uninstalling...")
    models.execute_kw(db, uid, password,
        'ir.module.module', 'button_immediate_uninstall',
        [module_ids]
    )
    
    print("✅ Module uninstalled!")
    print("\nNow:")
    print("1. Restart Odoo: docker restart odoo-rh-odoo-1")
    print("2. Wait 60 seconds")
    print("3. Go to Odoo Apps and INSTALL HR Management fresh")
    
except Exception as e:
    print(f"❌ Error: {e}")
