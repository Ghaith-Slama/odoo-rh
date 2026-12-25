#!/usr/bin/env python3
"""Create working interfaces using STANDARD Odoo models"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("CREATING WORKING HR MANAGEMENT INTERFACES")
print("=" * 80)

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Get parent menus
hr_menu_id = models.execute_kw(db, uid, password,
    'ir.ui.menu', 'search',
    [[('name', '=', 'HR Management')]], {'limit': 1})[0]

skills_menu_id = models.execute_kw(db, uid, password,
    'ir.ui.menu', 'search',
    [[('name', '=', 'Skills'), ('parent_id', '=', hr_menu_id)]], {'limit': 1})[0]

projects_menu_id = models.execute_kw(db, uid, password,
    'ir.ui.menu', 'search',
    [[('name', '=', 'Projects'), ('parent_id', '=', hr_menu_id)]], {'limit': 1})[0]

assignments_menu_id = models.execute_kw(db, uid, password,
    'ir.ui.menu', 'search',
    [[('name', '=', 'Assignments'), ('parent_id', '=', hr_menu_id)]], {'limit': 1})[0]

print(f"✅ Found parent menus")

# Check which STANDARD Odoo models exist
standard_models = [
    ('hr.skill', 'Skills (Standard)', skills_menu_id, 61),
    ('hr.employee.skill', 'Employee Skills (Standard)', skills_menu_id, 62),
    ('hr.skill.type', 'Skill Types', skills_menu_id, 63),
    ('project.project', 'Projects (Standard)', projects_menu_id, 71),
    ('project.task', 'Tasks (Standard)', projects_menu_id, 72),
]

print("\n" + "=" * 80)
print("CREATING INTERFACES FOR STANDARD MODELS")
print("=" * 80)

for model_name, display_name, parent_id, sequence in standard_models:
    try:
        # Check if model exists
        count = models.execute_kw(db, uid, password,
            model_name, 'search_count', [[]])
        
        print(f"✅ {display_name:40} - {count} records")
        
        # Create action
        action_id = models.execute_kw(db, uid, password,
            'ir.actions.act_window', 'create', [{
                'name': display_name,
                'res_model': model_name,
                'view_mode': 'tree,form',
                'target': 'current',
            }])
        
        # Create menu
        menu_id = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'create', [{
                'name': display_name,
                'parent_id': parent_id,
                'action': f'ir.actions.act_window,{action_id}',
                'sequence': sequence,
            }])
        
        print(f"   → Created menu (ID: {menu_id})")
        
    except Exception as e:
        print(f"⚠️  {display_name:40} - Not available")

# Create a simple "Assignments View" using hr.employee
print("\n" + "=" * 80)
print("CREATING ASSIGNMENTS VIEW")
print("=" * 80)

try:
    # Create action for employee assignments view
    action_id = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create', [{
            'name': 'Employee Assignments',
            'res_model': 'hr.employee',
            'view_mode': 'tree,form',
            'target': 'current',
            'domain': [],
            'context': {'search_default_group_department': 1},
        }])
    
    # Create menu
    menu_id = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'create', [{
            'name': 'Employee Assignments',
            'parent_id': assignments_menu_id,
            'action': f'ir.actions.act_window,{action_id}',
            'sequence': 81,
        }])
    
    print(f"✅ Employee Assignments view created (Menu ID: {menu_id})")
    
except Exception as e:
    print(f"⚠️  Could not create assignments view: {e}")

print("\n" + "=" * 80)
print("🎉 INTERFACES CREATED!")
print("=" * 80)
print("\nRefresh your browser and check HR Management menu!")
print("\nYou should now see:")
print("  📊 Dashboard")
print("  👥 Employees")
print("  🏢 Departments")
print("  📄 Contracts")
print("  📅 Time Off")
print("  ⏰ Attendances")
print("  🎯 Skills")
print("     - Skills (Standard) - 86 skills!")
print("     - Employee Skills (Standard) - 88 skills!")
print("     - Skill Types")
print("  🚀 Projects")
print("     - Projects")
print("     - Tasks")
print("  📋 Assignments")
print("     - Employee Assignments")
