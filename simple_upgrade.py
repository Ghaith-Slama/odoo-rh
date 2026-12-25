#!/usr/bin/env python3
"""Simple module upgrade"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔧 Upgrading HR Management...")

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Auth failed")
    exit(1)

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Mark module for upgrade
module_ids = models.execute_kw(db, uid, password,
    'ir.module.module', 'search',
    [[('name', '=', 'hr_management')]]
)

if module_ids:
    models.execute_kw(db, uid, password,
        'ir.module.module', 'write',
        [module_ids, {'state': 'to upgrade'}]
    )
    print("✅ Module marked for upgrade")
    print("\nNow go to Odoo:")
    print("1. Apps menu")
    print("2. Click 'Upgrade' on HR Management")
else:
    print("❌ Module not found")
