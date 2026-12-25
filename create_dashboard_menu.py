#!/usr/bin/env python3
"""Create Dashboard menu in HR Management"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎯 CREATING DASHBOARD MENU...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find HR Management root menu
    print("\n1. Finding HR Management menu...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id', 'name'], 'limit': 1}
    )
    
    if not root_menu:
        print("   ❌ HR Management menu not found!")
        exit(1)
    
    root_menu_id = root_menu[0]['id']
    print(f"   ✅ Found HR Management menu: ID {root_menu_id}")
    
    # Check if Dashboard menu already exists
    print("\n2. Checking for existing Dashboard menu...")
    existing = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]]
    )
    
    if existing:
        print(f"   ✅ Dashboard menu already exists: ID {existing[0]}")
        dashboard_menu_id = existing[0]
    else:
        # Find or create server action for dashboard
        print("\n3. Creating server action for Dashboard...")
        
        # Check if action exists
        action_ids = models.execute_kw(db, uid, password,
            'ir.actions.server', 'search',
            [[('name', '=', 'Open HR Dashboard')]]
        )
        
        if action_ids:
            action_id = action_ids[0]
            print(f"   ✅ Using existing action: ID {action_id}")
        else:
            # Get model ID for hr.management.dashboard
            model_ids = models.execute_kw(db, uid, password,
                'ir.model', 'search',
                [[('model', '=', 'hr.management.dashboard')]]
            )
            
            if not model_ids:
                print("   ❌ Dashboard model not found in database!")
                print("   Creating action to open employee list instead...")
                
                # Create action to open employees (fallback)
                action_id = models.execute_kw(db, uid, password,
                    'ir.actions.act_window', 'create',
                    [{
                        'name': 'HR Dashboard',
                        'res_model': 'hr.employee',
                        'view_mode': 'kanban,tree,form',
                        'target': 'current',
                    }]
                )
            else:
                # Create server action for dashboard
                action_code = """
# Delete old dashboard and create fresh one
model.search([]).unlink()
dashboard = model.create({'name': 'HR Management Dashboard'})

# Open it
action = {
    'type': 'ir.actions.act_window',
    'name': 'HR Dashboard',
    'res_model': 'hr.management.dashboard',
    'res_id': dashboard.id,
    'view_mode': 'form',
    'target': 'current',
}
"""
                action_id = models.execute_kw(db, uid, password,
                    'ir.actions.server', 'create',
                    [{
                        'name': 'Open HR Dashboard',
                        'model_id': model_ids[0],
                        'state': 'code',
                        'code': action_code,
                    }]
                )
            
            print(f"   ✅ Created action: ID {action_id}")
        
        # Create Dashboard menu
        print("\n4. Creating Dashboard menu...")
        dashboard_menu_id = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'create',
            [{
                'name': 'Dashboard',
                'parent_id': root_menu_id,
                'action': f'ir.actions.server,{action_id}',
                'sequence': 1,
            }]
        )
        print(f"   ✅ Created Dashboard menu: ID {dashboard_menu_id}")
    
    # Update sequence of other menus
    print("\n5. Updating menu sequences...")
    menus_to_update = [
        ('Employees', 10),
        ('Departments', 20),
        ('Contracts', 30),
        ('Time Off', 40),
        ('Attendances', 50),
    ]
    
    for menu_name, seq in menus_to_update:
        menu_ids = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search',
            [[('name', '=', menu_name), ('parent_id', '=', root_menu_id)]]
        )
        if menu_ids:
            models.execute_kw(db, uid, password,
                'ir.ui.menu', 'write',
                [menu_ids, {'sequence': seq}]
            )
            print(f"   ✅ Updated {menu_name} sequence to {seq}")
    
    print("\n" + "="*70)
    print("✅ DASHBOARD MENU CREATED!")
    print("="*70)
    print("\nNow:")
    print("1. Refresh your browser (Ctrl+Shift+R)")
    print("2. Look at HR Management menu in navbar")
    print("3. You should see: Dashboard | Employees | Departments | ...")
    print("4. Click Dashboard to see your beautiful KPI cards!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
