#!/usr/bin/env python3
"""FINAL FIX - Delete all old dashboards and update action"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("FINAL DASHBOARD FIX")
print("=" * 80)

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Step 1: DELETE ALL old dashboard records
print("\n1. Deleting ALL old dashboard records...")
dash_ids = models.execute_kw(db, uid, password,
    'hr.management.dashboard', 'search', [[]])

if dash_ids:
    models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'unlink', [dash_ids])
    print(f"✅ Deleted {len(dash_ids)} old records")

# Step 2: Update server action with CACHE INVALIDATION
print("\n2. Updating server action with cache invalidation...")
action_ids = models.execute_kw(db, uid, password,
    'ir.actions.server', 'search',
    [[('name', 'ilike', 'dashboard')]])

if action_ids:
    new_code = """
# ALWAYS create fresh dashboard (computed fields will calculate)
# Delete any existing
model.search([]).unlink()

# Create new one
dashboard = model.create({'name': 'HR Management Dashboard'})

# Invalidate all caches
env.registry.clear_caches()

# Open it
action = {
    'type': 'ir.actions.act_window',
    'name': 'HR Dashboard',
    'res_model': 'hr.management.dashboard',
    'res_id': dashboard.id,
    'view_mode': 'form',
    'view_id': 655,
    'target': 'current',
    'context': {'active_test': False},
}
"""
    
    models.execute_kw(db, uid, password,
        'ir.actions.server', 'write',
        [[action_ids[0]], {'code': new_code}])
    print(f"✅ Server action updated with cache invalidation!")

print("\n" + "=" * 80)
print("🎉 FINAL FIX APPLIED!")
print("=" * 80)
print("\nWhat changed:")
print("  - Server action now DELETES old dashboard")
print("  - Creates FRESH dashboard each time")
print("  - Clears Odoo cache")
print("  - Computed fields calculate fresh data")
print("\nTest:")
print("  1. Go to Dashboard → see real data")
print("  2. Go to Employees")
print("  3. Go back to Dashboard → STILL see real data!")
