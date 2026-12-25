#!/usr/bin/env python3
"""Fix dashboard as TransientModel"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("FIXING DASHBOARD AS TRANSIENT MODEL")
print("=" * 80)

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Update server action for TransientModel
print("\nUpdating server action...")
action_ids = models.execute_kw(db, uid, password,
    'ir.actions.server', 'search',
    [[('name', 'ilike', 'dashboard')]])

if action_ids:
    new_code = """
# TransientModel - create new temporary record each time
dashboard = model.create({'name': 'HR Management Dashboard'})

# Open it (computed fields will calculate fresh data)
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
    print("✅ Server action updated for TransientModel")

print("\n" + "=" * 80)
print("🎉 FIXED!")
print("=" * 80)
print("\nChanges:")
print("  - Dashboard is now TransientModel (temporary records)")
print("  - Fields have store=False (never stored)")
print("  - Computed fields ALWAYS calculate fresh")
print("  - New record created each time you open dashboard")
print("\nRESTART ODOO NOW:")
print("  docker restart odoo-rh-odoo-1")
