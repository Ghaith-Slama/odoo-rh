#!/usr/bin/env python3
"""Force upgrade HR Management module to register dashboard model"""
import xmlrpc.client
import os
from dotenv import load_dotenv

load_dotenv()

# Odoo connection
url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("=" * 70)
print("🔧 FORCING HR MANAGEMENT MODULE UPGRADE")
print("=" * 70)

try:
    # Connect
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Authenticated as user ID: {uid}")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find HR Management module
    module_id = models.execute_kw(db, uid, password,
        'ir.module.module', 'search',
        [[('name', '=', 'hr_management')]]
    )
    
    if not module_id:
        print("❌ HR Management module not found!")
        exit(1)
    
    print(f"✅ Found HR Management module ID: {module_id[0]}")
    
    # Get module state
    module_data = models.execute_kw(db, uid, password,
        'ir.module.module', 'read',
        [module_id], {'fields': ['name', 'state']}
    )
    
    print(f"📊 Current state: {module_data[0]['state']}")
    
    # Force upgrade
    print("\n⏳ Initiating module upgrade...")
    result = models.execute_kw(db, uid, password,
        'ir.module.module', 'button_immediate_upgrade',
        [module_id]
    )
    
    print("✅ Module upgrade initiated!")
    print("\n" + "=" * 70)
    print("🎉 UPGRADE COMPLETE!")
    print("=" * 70)
    print("\nNow refresh your browser and check:")
    print("1. HR Management → Dashboard (should work)")
    print("2. HR Management → Skills (new menu)")
    print("3. HR Management → Projects (new menu)")
    print("4. HR Management → Resources (new menu)")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
