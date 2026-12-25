#!/usr/bin/env python3
"""Update server action to open existing dashboard"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("Updating server action...")

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Update server action
action_ids = models.execute_kw(db, uid, password,
    'ir.actions.server', 'search',
    [[('name', 'ilike', 'dashboard')]])

if action_ids:
    new_code = """
# Get or create dashboard (computed fields will auto-calculate!)
dashboard_ids = model.search([], limit=1)
if dashboard_ids:
    dashboard = model.browse(dashboard_ids[0])
else:
    dashboard = model.create({'name': 'HR Management Dashboard'})

# Open it
action = {
    'type': 'ir.actions.act_window',
    'name': 'HR Dashboard',
    'res_model': 'hr.management.dashboard',
    'res_id': dashboard.id,
    'view_mode': 'form',
    'view_id': 655,
    'target': 'current',
}
"""
    
    models.execute_kw(db, uid, password,
        'ir.actions.server', 'write',
        [[action_ids[0]], {'code': new_code}])
    print(f"✅ Server action updated!")
    print("\nNow the dashboard will:")
    print("  - Use computed fields (always fresh data)")
    print("  - Open same record each time")
    print("  - Show real numbers ALWAYS!")

print("\n🎉 DONE! Test it now:")
print("1. Go to: HR Management → Dashboard")
print("2. You should see REAL DATA (25, 23, 9, 11...)")
print("3. Navigate away (e.g., Employees)")
print("4. Come back to Dashboard")
print("5. STILL see real data (not 0s)!")
