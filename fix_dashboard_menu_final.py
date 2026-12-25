#!/usr/bin/env python3
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🔧 Final fix for dashboard menu...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Get model ID
    model_ids = models.execute_kw(db, uid, password,
        'ir.model', 'search', [[('model', '=', 'hr.management.dashboard')]])
    
    # Update or create server action
    action_ids = models.execute_kw(db, uid, password,
        'ir.actions.server', 'search',
        [[('name', '=', 'Open HR Dashboard')]])
    
    code = '''dashboard = model.create({})
action = {
    'type': 'ir.actions.act_window',
    'res_model': 'hr.management.dashboard',
    'res_id': dashboard.id,
    'view_mode': 'form',
    'target': 'current',
}'''
    
    if action_ids:
        models.execute_kw(db, uid, password,
            'ir.actions.server', 'write',
            [[action_ids[0]], {
                'model_id': model_ids[0],
                'state': 'code',
                'code': code
            }])
        print(f"✅ Server action updated: {action_ids[0]}")
    
    # Update menu
    menu_ids = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard')]])
    
    if menu_ids and action_ids:
        models.execute_kw(db, uid, password,
            'ir.ui.menu', 'write',
            [[menu_ids[0]], {'action': f'ir.actions.server,{action_ids[0]}'}])
        print(f"✅ Menu linked to server action")
    
    print("\n✅ NOW: Refresh browser (Ctrl+Shift+R) and click Dashboard!")
    
except Exception as e:
    print(f"Error: {e}")
