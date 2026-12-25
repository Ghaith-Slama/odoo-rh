#!/usr/bin/env python3
"""
Check current status of HR Management module
"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Check employees
        print("="*60)
        print("EMPLOYEES:")
        emp_count = models.execute_kw(db, uid, password,
            'hr.employee', 'search_count', [[]])
        print(f"  Total employees: {emp_count}")
        
        active_emp = models.execute_kw(db, uid, password,
            'hr.employee', 'search_count', [[('active', '=', True)]])
        print(f"  Active employees: {active_emp}")
        
        # Check departments
        print("\n" + "="*60)
        print("DEPARTMENTS:")
        dept_count = models.execute_kw(db, uid, password,
            'hr.department', 'search_count', [[]])
        print(f"  Total departments: {dept_count}")
        
        # Check if skill categories exist
        print("\n" + "="*60)
        print("SKILL CATEGORIES:")
        try:
            cat_count = models.execute_kw(db, uid, password,
                'hr.skill.custom.category', 'search_count', [[]])
            print(f"  ✓ Model exists - {cat_count} categories")
            
            if cat_count > 0:
                cats = models.execute_kw(db, uid, password,
                    'hr.skill.custom.category', 'search_read',
                    [[]], {'fields': ['name'], 'limit': 5})
                for cat in cats:
                    print(f"    - {cat['name']}")
        except Exception as e:
            print(f"  ✗ Model not accessible: {str(e)[:100]}")
        
        # Check if skills exist
        print("\n" + "="*60)
        print("SKILLS:")
        try:
            skill_count = models.execute_kw(db, uid, password,
                'hr.skill.custom', 'search_count', [[]])
            print(f"  ✓ Model exists - {skill_count} skills")
            
            if skill_count > 0:
                skills = models.execute_kw(db, uid, password,
                    'hr.skill.custom', 'search_read',
                    [[]], {'fields': ['name', 'category_id'], 'limit': 5})
                for skill in skills:
                    cat_name = skill['category_id'][1] if skill.get('category_id') else 'No category'
                    print(f"    - {skill['name']} ({cat_name})")
        except Exception as e:
            print(f"  ✗ Model not accessible: {str(e)[:100]}")
        
        # Check menus
        print("\n" + "="*60)
        print("MENUS:")
        hr_mgmt_menus = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search_read',
            [[['name', 'ilike', 'HR Management']]],
            {'fields': ['name', 'parent_id'], 'limit': 1})
        
        if hr_mgmt_menus:
            root_menu_id = hr_mgmt_menus[0]['id']
            print(f"  ✓ HR Management menu found (ID: {root_menu_id})")
            
            # Get submenus
            submenus = models.execute_kw(db, uid, password,
                'ir.ui.menu', 'search_read',
                [[['parent_id', '=', root_menu_id]]],
                {'fields': ['name', 'sequence'], 'order': 'sequence'})
            
            print(f"\n  Submenus ({len(submenus)}):")
            for menu in submenus:
                print(f"    {menu['sequence']}. {menu['name']}")
        
        print("\n" + "="*60)
        print("\n🔧 DIAGNOSTIC:")
        print(f"  Employees: {emp_count} (Dashboard should show this)")
        print(f"  Departments: {dept_count} (Dashboard should show this)")
        
        if cat_count > 0 and skill_count > 0:
            print(f"  ✓ Skills data loaded ({cat_count} categories, {skill_count} skills)")
            print("\n  ⚠ If 'Skills' menu is not visible:")
            print("    1. The XML views need to be reloaded")
            print("    2. Module needs upgrade (but Neon timeout prevents it)")
            print("\n  💡 WORKAROUND:")
            print("    You can still access Skills via:")
            print("    - Developer Mode → Technical → Models")
            print("    - Search for: hr.skill.custom.category")
            print("    - Search for: hr.skill.custom")
        else:
            print("  ⚠ Skills data not loaded - demo data needs to be installed")
        
        print("="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
