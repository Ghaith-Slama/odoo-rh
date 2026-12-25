#!/usr/bin/env python3
"""Grant admin user HR Management rights"""

import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print("✅ Authenticated")

# Find HR Management Manager group
group_ids = models.execute_kw(db, uid, password,
    'res.groups', 'search',
    [[['name', '=', 'Manager'], ['category_id.name', '=', 'HR Management']]]
)

if not group_ids:
    print("⚠️  HR Management/Manager group not found!")
    print("   Searching for any HR Management group...")
    group_ids = models.execute_kw(db, uid, password,
        'res.groups', 'search',
        [[['category_id.name', '=', 'HR Management']]]
    )

if group_ids:
    print(f"✅ Found group ID: {group_ids[0]}")
    
    # Add admin user to group
    models.execute_kw(db, uid, password,
        'res.users', 'write',
        [[uid], {'groups_id': [(4, group_ids[0])]}]
    )
    print("✅ Admin user added to HR Management group!")
    print("\n🎯 Reload browser to see HR Management menu!")
else:
    print("❌ No HR Management groups found in database")
    print("   Module security rules not loaded properly")
