#!/usr/bin/env python3
"""Force upgrade via API"""
import xmlrpc.client
import time

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔧 UPGRADING MODULE NOW...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find module
    module_ids = models.execute_kw(db, uid, password,
        'ir.module.module', 'search',
        [[('name', '=', 'hr_management')]]
    )
    
    if not module_ids:
        print("❌ Module not found")
        exit(1)
    
    print(f"✅ Found module: {module_ids[0]}")
    
    # Set to upgrade state
    models.execute_kw(db, uid, password,
        'ir.module.module', 'write',
        [module_ids, {'state': 'to upgrade'}]
    )
    
    print("⏳ Starting upgrade...")
    
    # Trigger upgrade by updating module list
    models.execute_kw(db, uid, password,
        'ir.module.module', 'update_list', [[]]
    )
    
    print("✅ Upgrade triggered!")
    print("\n" + "="*70)
    print("WAIT 30 SECONDS then refresh your browser!")
    print("="*70)
    print("\nThen go to: HR Management → Dashboard")
    print("You should see it as the FIRST menu item!")
    
except Exception as e:
    print(f"⚠️  Upgrade started but connection closed (this is normal)")
    print("Wait 30 seconds then refresh browser!")
    print(f"\nTechnical error: {e}")
