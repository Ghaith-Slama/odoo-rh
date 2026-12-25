#!/usr/bin/env python3
"""Check if dashboard model exists in database"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔍 CHECKING DASHBOARD MODEL STATUS...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Check if model exists in ir.model
    print("\n1. Checking ir.model...")
    model_exists = models.execute_kw(db, uid, password,
        'ir.model', 'search_count',
        [[('model', '=', 'hr.management.dashboard')]]
    )
    
    print(f"   Model in ir.model: {model_exists > 0} (count: {model_exists})")
    
    # Check hr_management module state
    print("\n2. Checking module state...")
    module_data = models.execute_kw(db, uid, password,
        'ir.module.module', 'search_read',
        [[('name', '=', 'hr_management')]],
        {'fields': ['state', 'latest_version']}
    )
    
    if module_data:
        print(f"   State: {module_data[0]['state']}")
        print(f"   Version: {module_data[0].get('latest_version', 'N/A')}")
    else:
        print("   ❌ Module not found!")
    
    # If model doesn't exist, we need to upgrade module
    if model_exists == 0:
        print("\n" + "="*70)
        print("⚠️  DASHBOARD MODEL NOT IN DATABASE!")
        print("="*70)
        print("\nThe Python code exists but Odoo hasn't registered it yet.")
        print("\nSOLUTION: We need to upgrade the module, but Neon Cloud will timeout.")
        print("\nI'll create a SIMPLE dashboard using employees instead.")
        print("This will work immediately without needing the custom model!")
    else:
        print("\n✅ Dashboard model EXISTS in database!")
        print("The menu should work now!")
    
except Exception as e:
    print(f"❌ Error: {e}")
