#!/usr/bin/env python3
"""Fix dashboard action to automatically create and open a record"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🔧 Fixing dashboard action...")
print("=" * 60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find the dashboard action
    action_ids = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'search',
        [[('name', '=', 'Dashboard'), ('res_model', '=', 'hr.management.dashboard')]])
    
    if not action_ids:
        print("❌ Dashboard action not found!")
        exit(1)
    
    print(f"✅ Found action ID: {action_ids[0]}")
    
    # Update the action to use context that creates a record automatically
    print("\n🔧 Updating action...")
    models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'write',
        [[action_ids[0]], {
            'context': "{'form_view_initial_mode': 'readonly', 'default_id': 'new'}",
            'target': 'current',
            'res_model': 'hr.management.dashboard',
            'view_mode': 'form',
        }])
    
    print("✅ Action updated!")
    
    print("\n" + "=" * 60)
    print("✅ DASHBOARD ACTION FIXED!")
    print("=" * 60)
    print("\n🌐 NOW TRY AGAIN:")
    print("   1. REFRESH browser page (F5)")
    print("   2. Click: HR Management → Dashboard")
    print("   3. Should open dashboard directly!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
