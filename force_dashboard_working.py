#!/usr/bin/env python3
"""Force dashboard to work by using the original views"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔧 FORCING ORIGINAL BEAUTIFUL DASHBOARD TO WORK...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Check if dashboard model exists
    print("\n1. Checking dashboard model...")
    model_exists = models.execute_kw(db, uid, password,
        'ir.model', 'search_count',
        [[('model', '=', 'hr.management.dashboard')]]
    )
    
    if model_exists:
        print(f"   ✅ Model exists in database")
        
        # Find the view
        print("\n2. Looking for dashboard view...")
        view_ids = models.execute_kw(db, uid, password,
            'ir.ui.view', 'search',
            [[('name', 'like', 'hr.management.dashboard%')]]
        )
        
        if view_ids:
            print(f"   ✅ Found {len(view_ids)} dashboard views")
            view_id = view_ids[0]
        else:
            print("   ⚠️  No views found, will use default")
            view_id = False
        
        # Find HR Management menu
        print("\n3. Finding HR Management menu...")
        root_menu = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search_read',
            [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
            {'fields': ['id'], 'limit': 1}
        )
        
        root_menu_id = root_menu[0]['id']
        
        # Delete old Dashboard menu
        print("\n4. Cleaning old Dashboard menu...")
        old_menus = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search',
            [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]]
        )
        if old_menus:
            models.execute_kw(db, uid, password,
                'ir.ui.menu', 'unlink', [old_menus])
            print("   ✅ Deleted old menu")
        
        # Delete old actions
        old_actions = models.execute_kw(db, uid, password,
            'ir.actions.server', 'search',
            [[('name', '=', 'Open HR Dashboard')]]
        )
        if old_actions:
            models.execute_kw(db, uid, password,
                'ir.actions.server', 'unlink', [old_actions])
        
        old_actions2 = models.execute_kw(db, uid, password,
            'ir.actions.act_window', 'search',
            [[('name', '=', 'HR Dashboard')]]
        )
        if old_actions2:
            models.execute_kw(db, uid, password,
                'ir.actions.act_window', 'unlink', [old_actions2])
        
        # Create window action to open dashboard form
        print("\n5. Creating dashboard window action...")
        action_id = models.execute_kw(db, uid, password,
            'ir.actions.act_window', 'create',
            [{
                'name': 'HR Dashboard',
                'res_model': 'hr.management.dashboard',
                'view_mode': 'form',
                'target': 'current',
                'view_id': view_id if view_id else False,
            }]
        )
        print(f"   ✅ Created action: ID {action_id}")
        
        # Create Dashboard menu
        print("\n6. Creating Dashboard menu...")
        dashboard_menu_id = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'create',
            [{
                'name': 'Dashboard',
                'parent_id': root_menu_id,
                'action': f'ir.actions.act_window,{action_id}',
                'sequence': 1,
            }]
        )
        print(f"   ✅ Created menu: ID {dashboard_menu_id}")
        
        print("\n" + "="*70)
        print("✅ DASHBOARD CONFIGURED!")
        print("="*70)
        print("\nThe dashboard should now open with the beautiful cards!")
        print("\nIf you still get errors, it means Odoo's Python registry")
        print("hasn't loaded the model properly due to Neon Cloud timeouts.")
        print("\nRefresh your browser and try clicking Dashboard!")
        
    else:
        print("   ❌ Model doesn't exist in database!")
        print("\nThe hr.management.dashboard model was never created.")
        print("This requires upgrading the module, which times out on Neon Cloud.")
        print("\nOnly solution: Switch to Local PostgreSQL")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
