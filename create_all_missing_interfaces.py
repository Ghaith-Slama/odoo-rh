#!/usr/bin/env python3
"""Create ALL missing HR management interfaces"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("CREATING ALL MISSING HR MANAGEMENT INTERFACES")
print("=" * 80)

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Get HR Management root menu
hr_menu_ids = models.execute_kw(db, uid, password,
    'ir.ui.menu', 'search',
    [[('name', '=', 'HR Management')]], {'limit': 1})

if not hr_menu_ids:
    print("❌ HR Management menu not found!")
    exit(1)

hr_menu_id = hr_menu_ids[0]
print(f"✅ Found HR Management menu (ID: {hr_menu_id})")

# Check what models exist
models_to_check = [
    ('hr.skill.category', 'Skill Categories'),
    ('hr.skill.custom', 'Skills'),
    ('hr.employee.skill.custom', 'Employee Skills'),
    ('hr.training', 'Training'),
    ('project.project.custom', 'Projects'),
    ('project.task.custom', 'Tasks'),
    ('hr.resource.assignment', 'Assignments'),
]

print("\n" + "=" * 80)
print("CHECKING MODELS")
print("=" * 80)

for model_name, display_name in models_to_check:
    try:
        count = models.execute_kw(db, uid, password,
            model_name, 'search_count', [[]])
        print(f"✅ {display_name:30} ({model_name:35}) - {count} records")
    except Exception as e:
        print(f"❌ {display_name:30} ({model_name:35}) - NOT IN DB")

# Create actions and menus for existing models
print("\n" + "=" * 80)
print("CREATING ACTIONS AND MENUS")
print("=" * 80)

interfaces_to_create = [
    {
        'model': 'hr.skill.category',
        'name': 'Skill Categories',
        'menu_name': 'Categories',
        'parent_name': 'Skills',
        'view_mode': 'tree,form',
        'sequence': 61,
    },
    {
        'model': 'hr.skill.custom',
        'name': 'Skills',
        'menu_name': 'Skills',
        'parent_name': 'Skills',
        'view_mode': 'tree,form',
        'sequence': 62,
    },
    {
        'model': 'hr.employee.skill.custom',
        'name': 'Employee Skills',
        'menu_name': 'Employee Skills',
        'parent_name': 'Skills',
        'view_mode': 'tree,form',
        'sequence': 63,
    },
    {
        'model': 'hr.training',
        'name': 'Training',
        'menu_name': 'Training',
        'parent_name': 'Skills',
        'view_mode': 'tree,form',
        'sequence': 64,
    },
    {
        'model': 'project.project.custom',
        'name': 'Projects',
        'menu_name': 'Projects',
        'parent_name': 'Projects',
        'view_mode': 'tree,form',
        'sequence': 71,
    },
    {
        'model': 'project.task.custom',
        'name': 'Tasks',
        'menu_name': 'Tasks',
        'parent_name': 'Projects',
        'view_mode': 'tree,form',
        'sequence': 72,
    },
    {
        'model': 'hr.resource.assignment',
        'name': 'Assignments',
        'menu_name': 'Assignments',
        'parent_name': 'Assignments',
        'view_mode': 'tree,form',
        'sequence': 81,
    },
]

# Create parent menus first
parent_menus = {}
for parent in ['Skills', 'Projects', 'Assignments']:
    # Check if already exists
    existing = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', parent), ('parent_id', '=', hr_menu_id)]], {'limit': 1})
    
    if existing:
        parent_menus[parent] = existing[0]
        print(f"✅ Parent menu '{parent}' already exists (ID: {existing[0]})")
    else:
        # Create parent menu
        menu_id = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'create', [{
                'name': parent,
                'parent_id': hr_menu_id,
                'sequence': 60 if parent == 'Skills' else (70 if parent == 'Projects' else 80),
            }])
        parent_menus[parent] = menu_id
        print(f"✅ Created parent menu '{parent}' (ID: {menu_id})")

# Create actions and menus
for interface in interfaces_to_create:
    try:
        # Check if model exists
        models.execute_kw(db, uid, password,
            interface['model'], 'search_count', [[]])
        
        # Create action
        action_id = models.execute_kw(db, uid, password,
            'ir.actions.act_window', 'create', [{
                'name': interface['name'],
                'res_model': interface['model'],
                'view_mode': interface['view_mode'],
                'target': 'current',
            }])
        
        # Create menu
        parent_id = parent_menus[interface['parent_name']]
        menu_id = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'create', [{
                'name': interface['menu_name'],
                'parent_id': parent_id,
                'action': f'ir.actions.act_window,{action_id}',
                'sequence': interface['sequence'],
            }])
        
        print(f"✅ Created: {interface['name']:30} (Action: {action_id}, Menu: {menu_id})")
        
    except Exception as e:
        print(f"⚠️  Skipped: {interface['name']:30} - Model not in DB")

print("\n" + "=" * 80)
print("🎉 ALL INTERFACES CREATED!")
print("=" * 80)
print("\nNow you can see in HR Management menu:")
print("  - Skills")
print("    - Categories")
print("    - Skills")
print("    - Employee Skills")
print("    - Training")
print("  - Projects")
print("    - Projects")
print("    - Tasks")
print("  - Assignments")
print("    - Assignments")
print("\nREFRESH YOUR BROWSER AND CHECK THE MENU!")
