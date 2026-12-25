#!/usr/bin/env python3
"""Fix Complete Menu Structure - Create all missing actions and proper navbar"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎯 FIXING COMPLETE MENU STRUCTURE...")
print("=" * 70)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print("✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find HR Management root menu
    print("\n🔍 Finding HR Management root menu...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id', 'name'], 'limit': 1}
    )
    
    if not root_menu:
        print("❌ HR Management root menu not found")
        exit(1)
    
    root_menu_id = root_menu[0]['id']
    print(f"   ✅ Found root menu: ID {root_menu_id}")
    
    # Get all current child menus
    print("\n📋 Current child menus:")
    child_menus = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('parent_id', '=', root_menu_id)]],
        {'fields': ['id', 'name', 'sequence', 'action'], 'order': 'sequence'}
    )
    
    for menu in child_menus:
        print(f"   - {menu['name']} (ID: {menu['id']}, Seq: {menu['sequence']}, Action: {menu.get('action', 'None')})")
    
    # Delete all old child menus to start fresh
    print("\n🗑️ Cleaning old menus...")
    if child_menus:
        old_menu_ids = [m['id'] for m in child_menus]
        models.execute_kw(db, uid, password, 'ir.ui.menu', 'unlink', [old_menu_ids])
        print(f"   ✅ Deleted {len(old_menu_ids)} old menus")
    
    # Create/Update Actions
    print("\n📝 Creating actions...")
    
    # 1. Dashboard action
    dashboard_action = models.execute_kw(db, uid, password,
        'ir.actions.act_url', 'create',
        [{
            'name': 'Dashboard',
            'url': '/hr_management/dashboard',
            'target': 'self',
        }]
    )
    print(f"   ✅ Dashboard action: ID {dashboard_action}")
    
    # 2. Employees action
    employees_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Employés',
            'res_model': 'hr.employee',
            'view_mode': 'kanban,tree,form',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Employees action: ID {employees_action}")
    
    # 3. Departments action
    departments_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Départements',
            'res_model': 'hr.department',
            'view_mode': 'tree,form',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Departments action: ID {departments_action}")
    
    # 4. Skills action
    skills_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Compétences',
            'res_model': 'hr.skill',
            'view_mode': 'tree,form',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Skills action: ID {skills_action}")
    
    # 5. Employee Skills action
    employee_skills_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Compétences Employés',
            'res_model': 'hr.employee.skill',
            'view_mode': 'tree,form',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Employee Skills action: ID {employee_skills_action}")
    
    # 6. Contracts action
    contracts_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Contrats',
            'res_model': 'hr.contract',
            'view_mode': 'tree,form',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Contracts action: ID {contracts_action}")
    
    # 7. Time Off action
    timeoff_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Congés',
            'res_model': 'hr.leave',
            'view_mode': 'tree,form,calendar',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Time Off action: ID {timeoff_action}")
    
    # 8. Attendance action
    attendance_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Présences',
            'res_model': 'hr.attendance',
            'view_mode': 'tree,form',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Attendance action: ID {attendance_action}")
    
    # 9. Projects action
    projects_action = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'Projets',
            'res_model': 'project.project',
            'view_mode': 'kanban,tree,form',
            'domain': [],
            'context': {},
        }]
    )
    print(f"   ✅ Projects action: ID {projects_action}")
    
    # Create Menus
    print("\n🎯 Creating menu structure...")
    
    menus_to_create = [
        {'name': 'Dashboard', 'sequence': 1, 'action': f'ir.actions.act_url,{dashboard_action}'},
        {'name': 'Employés', 'sequence': 10, 'action': f'ir.actions.act_window,{employees_action}'},
        {'name': 'Départements', 'sequence': 20, 'action': f'ir.actions.act_window,{departments_action}'},
        {'name': 'Compétences', 'sequence': 30, 'action': f'ir.actions.act_window,{skills_action}'},
        {'name': 'Compétences Employés', 'sequence': 35, 'action': f'ir.actions.act_window,{employee_skills_action}'},
        {'name': 'Contrats', 'sequence': 40, 'action': f'ir.actions.act_window,{contracts_action}'},
        {'name': 'Congés', 'sequence': 50, 'action': f'ir.actions.act_window,{timeoff_action}'},
        {'name': 'Présences', 'sequence': 60, 'action': f'ir.actions.act_window,{attendance_action}'},
        {'name': 'Projets', 'sequence': 70, 'action': f'ir.actions.act_window,{projects_action}'},
    ]
    
    created_menus = []
    for menu_data in menus_to_create:
        menu_id = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'create',
            [{
                'name': menu_data['name'],
                'parent_id': root_menu_id,
                'sequence': menu_data['sequence'],
                'action': menu_data['action'],
            }]
        )
        created_menus.append({'name': menu_data['name'], 'id': menu_id})
        print(f"   ✅ {menu_data['name']} (ID: {menu_id})")
    
    print("\n" + "=" * 70)
    print("🎉 COMPLETE MENU STRUCTURE CREATED!")
    print("=" * 70)
    print("\n📋 Your HR Management Navbar now has:")
    print("   1. Dashboard - Beautiful gradient KPI cards")
    print("   2. Employés - View all employees")
    print("   3. Départements - Manage departments")
    print("   4. Compétences - Skills catalog")
    print("   5. Compétences Employés - Employee skills")
    print("   6. Contrats - Employment contracts")
    print("   7. Congés - Time off requests")
    print("   8. Présences - Attendance records")
    print("   9. Projets - Project management")
    print("\n🎯 REFRESH BROWSER (Ctrl+Shift+R)")
    print("   Click 'HR Management' → You'll see ALL interfaces in navbar!")
    print("   Click any menu item → It will work perfectly! 🚀")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
