#!/usr/bin/env python3
"""
Check what Skills functionality exists in Employee form
"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔍 CHECKING SKILLS IN EMPLOYEE FORM")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated\n")
        
        # Check 1: Get fields on hr.employee
        print("TEST 1: Checking hr.employee fields...")
        print("-"*60)
        
        try:
            employee_fields = models.execute_kw(db, uid, password,
                'hr.employee', 'fields_get', [])
            
            # Check for skill-related fields
            skill_fields = {}
            for field_name, field_info in employee_fields.items():
                if 'skill' in field_name.lower():
                    skill_fields[field_name] = field_info
            
            if skill_fields:
                print("✓ Found skill-related fields on hr.employee:")
                for fname, finfo in skill_fields.items():
                    ftype = finfo.get('type', 'unknown')
                    string = finfo.get('string', 'N/A')
                    relation = finfo.get('relation', '')
                    print(f"  - {fname:30} ({ftype:15}) → {string}")
                    if relation:
                        print(f"    Related to model: {relation}")
            else:
                print("✗ No skill fields found on hr.employee")
                
        except Exception as e:
            print(f"✗ Error: {str(e)[:100]}")
        
        # Check 2: Check which Skills models exist
        print("\n" + "="*60)
        print("TEST 2: Checking which Skills models exist...")
        print("-"*60)
        
        models_to_check = {
            'hr.skill': 'Odoo STANDARD Skills (old)',
            'hr.skill.custom': 'OUR CUSTOM Skills',
            'hr.employee.skill': 'Odoo STANDARD Employee Skills',
            'hr.employee.skill.custom': 'OUR CUSTOM Employee Skills',
        }
        
        for model_name, description in models_to_check.items():
            try:
                count = models.execute_kw(db, uid, password,
                    model_name, 'search_count', [[]])
                print(f"  ✓ {model_name:30} EXISTS - {description} ({count} records)")
            except Exception as e:
                if "doesn't exist" in str(e):
                    print(f"  ✗ {model_name:30} DOES NOT EXIST")
                else:
                    print(f"  ? {model_name:30} ERROR")
        
        # Check 3: Check Skills menus
        print("\n" + "="*60)
        print("TEST 3: Checking Skills menus...")
        print("-"*60)
        
        try:
            all_menus = models.execute_kw(db, uid, password,
                'ir.ui.menu', 'search_read',
                [[['name', 'ilike', 'skill']]],
                {'fields': ['name', 'parent_id'], 'limit': 20})
            
            if all_menus:
                print(f"✓ Found {len(all_menus)} menu(s) with 'skill' in name:")
                for menu in all_menus:
                    parent = menu.get('parent_id', [False, 'No parent'])[1]
                    print(f"  - {menu['name']:40} (Parent: {parent})")
            else:
                print("✗ No Skills menus found")
        except Exception as e:
            print(f"✗ Error: {str(e)[:100]}")
        
        # Final verdict
        print("\n" + "="*60)
        print("VERDICT:")
        print("="*60)
        
        if skill_fields:
            print("\n✅ YES - You have Skills INPUT in Employee form!")
            print("   This is probably Odoo STANDARD hr.skill (not our custom one)")
            print("\n📋 EXPLANATION:")
            print("   1. Odoo 17 has built-in Skills module (hr_skills)")
            print("   2. It provides basic Skills tab in Employee form")
            print("   3. OUR CUSTOM Skills (hr.skill.custom) are DIFFERENT")
            print("   4. Our custom has: Categories, Levels, Certifications")
            print("   5. Standard Odoo Skills are simpler")
            print("\n💡 WHAT YOU'RE SEEING:")
            print("   - Employee form → Skills tab = Odoo STANDARD")
            print("   - Our CUSTOM Skills need tables created (upgrade)")
            print("   - Both can coexist but serve different purposes")
        else:
            print("\n✗ No Skills fields found")
        
        print("="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
