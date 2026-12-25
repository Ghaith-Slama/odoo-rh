#!/usr/bin/env python3
"""Delete broken menu items from database"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔧 FIXING DATABASE - Removing broken menu items...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find and delete dashboard menu
    print("\n1. Looking for dashboard menu...")
    menu_ids = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id.name', '=', 'HR Management')]]
    )
    
    if menu_ids:
        print(f"   Found dashboard menu: {menu_ids}")
        models.execute_kw(db, uid, password,
            'ir.ui.menu', 'unlink', [menu_ids])
        print("   ✅ Deleted dashboard menu")
    else:
        print("   No dashboard menu found")
    
    # Find and delete broken server action
    print("\n2. Looking for dashboard action...")
    action_ids = models.execute_kw(db, uid, password,
        'ir.actions.server', 'search',
        [[('name', '=', 'Open HR Dashboard')]]
    )
    
    if action_ids:
        print(f"   Found action: {action_ids}")
        models.execute_kw(db, uid, password,
            'ir.actions.server', 'unlink', [action_ids])
        print("   ✅ Deleted dashboard action")
    else:
        print("   No action found")
    
    # Find and delete broken views
    print("\n3. Looking for broken employee views...")
    view_ids = models.execute_kw(db, uid, password,
        'ir.ui.view', 'search',
        [[('name', 'like', 'hr.employee.%management')]]
    )
    
    if view_ids:
        print(f"   Found {len(view_ids)} views")
        models.execute_kw(db, uid, password,
            'ir.ui.view', 'unlink', [view_ids])
        print("   ✅ Deleted broken views")
    else:
        print("   No broken views found")
    
    print("\n" + "="*70)
    print("✅ DATABASE FIXED!")
    print("="*70)
    print("\nNow:")
    print("1. Refresh your browser (Ctrl+Shift+R)")
    print("2. Navigate to: HR Management menu")
    print("3. You should see: Employees, Departments, etc.")
    print("4. No more errors!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
