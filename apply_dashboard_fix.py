#!/usr/bin/env python3
"""Apply complete dashboard fix - create server action"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🔧 Creating server action for dashboard...")
print("=" * 60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Get model ID for hr.management.dashboard
    model_ids = models.execute_kw(db, uid, password,
        'ir.model', 'search',
        [[('model', '=', 'hr.management.dashboard')]])
    
    if not model_ids:
        print("❌ Dashboard model not found!")
        exit(1)
    
    print(f"✅ Found model ID: {model_ids[0]}")
    
    # Check if server action already exists
    existing_action = models.execute_kw(db, uid, password,
        'ir.actions.server', 'search',
        [[('name', '=', 'Open HR Dashboard')]])
    
    if existing_action:
        print(f"⚠️  Server action already exists (ID: {existing_action[0]}), updating...")
        action_id = existing_action[0]
        models.execute_kw(db, uid, password,
            'ir.actions.server', 'write',
            [[action_id], {
                'model_id': model_ids[0],
                'state': 'code',
                'code': '''# Create a new dashboard record
dashboard = model.create({})
# Open it in form view
action = {
    'type': 'ir.actions.act_window',
    'res_model': 'hr.management.dashboard',
    'res_id': dashboard.id,
    'view_mode': 'form',
    'target': 'current',
}'''
            }])
    else:
        print("✨ Creating new server action...")
        action_id = models.execute_kw(db, uid, password,
            'ir.actions.server', 'create',
            [{
                'name': 'Open HR Dashboard',
                'model_id': model_ids[0],
                'state': 'code',
                'code': '''# Create a new dashboard record
dashboard = model.create({})
# Open it in form view
action = {
    'type': 'ir.actions.act_window',
    'res_model': 'hr.management.dashboard',
    'res_id': dashboard.id,
    'view_mode': 'form',
    'target': 'current',
}'''
            }])
    
    print(f"✅ Server action ready (ID: {action_id})")
    
    # Update menu to use server action
    print("\n🔧 Updating menu item...")
    menu_ids = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id', '!=', False)]])
    
    if menu_ids:
        models.execute_kw(db, uid, password,
            'ir.ui.menu', 'write',
            [[menu_ids[0]], {
                'action': f'ir.actions.server,{action_id}'
            }])
        print(f"✅ Menu updated (ID: {menu_ids[0]})")
    
    print("\n" + "=" * 60)
    print("✅ DASHBOARD FULLY FIXED!")
    print("=" * 60)
    print("\n🌐 NOW TRY:")
    print("   1. REFRESH browser (F5)")
    print("   2. Click: HR Management → Dashboard")
    print("   3. Should show beautiful dashboard cards!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
