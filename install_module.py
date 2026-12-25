#!/usr/bin/env python3
"""Install hr_management module in Odoo via XML-RPC"""

import xmlrpc.client
import os

# Connection details
url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"  # Change if different

# Connect
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
print(f"Connecting to {url}...")

# Authenticate
uid = common.authenticate(db, username, password, {})
if not uid:
    print("❌ Authentication failed!")
    exit(1)

print(f"✅ Authenticated as user ID: {uid}")

# Models proxy
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Search for hr_management module
print("\nSearching for hr_management module...")
module_ids = models.execute_kw(db, uid, password,
    'ir.module.module', 'search',
    [[['name', '=', 'hr_management']]]
)

if not module_ids:
    print("❌ Module hr_management not found in database!")
    print("   The module needs to be in addons path and apps list updated.")
    exit(1)

module_id = module_ids[0]
print(f"✅ Found module ID: {module_id}")

# Get module info
module_info = models.execute_kw(db, uid, password,
    'ir.module.module', 'read',
    [module_id], {'fields': ['name', 'state', 'shortdesc']}
)[0]

print(f"\nModule Info:")
print(f"  Name: {module_info['name']}")
print(f"  Description: {module_info['shortdesc']}")
print(f"  State: {module_info['state']}")

# Install if not installed
if module_info['state'] in ['uninstalled', 'to install']:
    print(f"\n🔧 Installing module...")
    try:
        models.execute_kw(db, uid, password,
            'ir.module.module', 'button_immediate_install',
            [[module_id]]
        )
        print("✅ Module installed successfully!")
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        exit(1)
elif module_info['state'] == 'installed':
    print("\n✅ Module already installed!")
    print("   Try upgrading instead...")
    try:
        models.execute_kw(db, uid, password,
            'ir.module.module', 'button_immediate_upgrade',
            [[module_id]]
        )
        print("✅ Module upgraded successfully!")
    except Exception as e:
        print(f"⚠️  Upgrade failed: {e}")
        print("   Module might be working despite this error.")
else:
    print(f"\n⚠️  Module state: {module_info['state']}")

print("\n🎯 Done! Restart your browser and check for HR Management menu.")
