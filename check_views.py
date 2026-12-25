import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Check all dashboard views
views = models.execute_kw(db, uid, password,
    'ir.ui.view', 'search_read',
    [[('model', '=', 'hr.management.dashboard')]],
    {'fields': ['id', 'name', 'priority', 'active']})

print("ALL DASHBOARD VIEWS IN DATABASE:")
for v in views:
    print(f"  ID: {v['id']}, Name: {v['name']}, Priority: {v['priority']}, Active: {v['active']}")

# Check dashboard action
actions = models.execute_kw(db, uid, password,
    'ir.actions.server', 'search_read',
    [[('name', 'ilike', 'dashboard')]],
    {'fields': ['id', 'name', 'model_id']})

print("\nDASHBOARD ACTIONS:")
for a in actions:
    print(f"  ID: {a['id']}, Name: {a['name']}")

# Check menu
menus = models.execute_kw(db, uid, password,
    'ir.ui.menu', 'search_read',
    [[('name', '=', 'Dashboard')]],
    {'fields': ['id', 'name', 'action']})

print("\nDASHBOARD MENU:")
for m in menus:
    print(f"  ID: {m['id']}, Name: {m['name']}, Action: {m['action']}")
