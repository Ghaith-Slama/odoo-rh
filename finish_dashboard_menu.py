#!/usr/bin/env python3
"""Finish creating dashboard menu"""
import xmlrpc.client
import time

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔧 Finishing dashboard setup...")

time.sleep(5)  # Wait for Odoo to recover

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print("✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find HR Management menu
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id'], 'limit': 1}
    )
    root_menu_id = root_menu[0]['id']
    
    # Check if Dashboard menu exists
    existing = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]]
    )
    
    if existing:
        print("✅ Dashboard menu already exists!")
    else:
        # Create menu pointing to action 260
        menu_id = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'create',
            [{
                'name': 'Dashboard',
                'parent_id': root_menu_id,
                'sequence': 1,
                'action': 'ir.actions.act_window,260',
            }]
        )
        print(f"✅ Dashboard menu created: ID {menu_id}")
    
    print("\n" + "="*70)
    print("🎉 PERFECT DASHBOARD READY!")
    print("="*70)
    print("\n🎯 REFRESH YOUR BROWSER (Ctrl+Shift+R)")
    print("Then click Dashboard to see the beautiful professional UI!")
    
except Exception as e:
    print(f"❌ Error: {e}")
