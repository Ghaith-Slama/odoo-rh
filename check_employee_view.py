#!/usr/bin/env python3
"""
Check if our custom employee view with Skills tab is loaded
"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔍 CHECKING EMPLOYEE VIEWS")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated\n")
        
        # Check all views for hr.employee model
        print("Checking views for hr.employee model...")
        print("-"*60)
        
        views = models.execute_kw(db, uid, password,
            'ir.ui.view', 'search_read',
            [[['model', '=', 'hr.employee'], ['type', '=', 'form']]],
            {'fields': ['name', 'xml_id', 'arch_db'], 'limit': 10})
        
        print(f"Found {len(views)} form views for hr.employee:\n")
        
        skills_tab_found = False
        
        for view in views:
            view_name = view.get('name', 'Unknown')
            xml_id = view.get('xml_id', 'No XML ID')
            arch = view.get('arch_db', '')
            
            # Check if this view has Skills tab
            has_skills = 'skill' in arch.lower() and 'page' in arch.lower()
            
            print(f"View: {view_name}")
            print(f"  XML ID: {xml_id}")
            print(f"  Has Skills content: {has_skills}")
            
            if has_skills:
                # Check if it's our custom view
                if 'hr_management' in xml_id or 'skill_ids' in arch:
                    print(f"  ✓ This is OUR CUSTOM view with Skills!")
                    skills_tab_found = True
                else:
                    print(f"  (Standard Odoo view)")
            print()
        
        print("="*60)
        print("VERDICT:")
        print("="*60)
        
        if skills_tab_found:
            print("\n✅ Our custom employee view WITH Skills tab IS loaded!")
            print("   But Skills tab might be hidden because:")
            print("   1. skill_ids field points to hr.employee.skill.custom")
            print("   2. That model doesn't exist in database")
            print("   3. Odoo hides the tab when related model is missing")
        else:
            print("\n❌ Our custom employee view NOT found!")
            print("   This means employee_views.xml was not loaded")
            print("   OR it was overridden by standard Odoo views")
        
        print("\n💡 SOLUTION:")
        print("   Even if view is loaded, Skills tab won't show because:")
        print("   - skill_ids → hr.employee.skill.custom (doesn't exist)")
        print("   - Need to create hr.employee.skill.custom tables")
        print("   - Only possible with module upgrade")
        print("   - Module upgrade needs PostgreSQL local")
        
        print("="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
