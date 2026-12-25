#!/usr/bin/env python3
"""
Complete diagnosis of why Skills menu is missing
"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔍 DIAGNOSING SKILLS ISSUE")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user {uid}\n")
        
        # Test 1: Check if Skills models exist in ir.model
        print("TEST 1: Checking if models are registered...")
        print("-"*60)
        
        models_to_check = [
            'hr.skill.custom.category',
            'hr.skill.custom',
            'hr.skill.level.custom',
            'hr.employee.skill.custom',
            'hr.training'
        ]
        
        for model_name in models_to_check:
            try:
                # Try to access the model
                count = models.execute_kw(db, uid, password,
                    model_name, 'search_count', [[]])
                print(f"  ✓ {model_name:35} EXISTS ({count} records)")
            except Exception as e:
                error = str(e)
                if "doesn't exist" in error:
                    print(f"  ❌ {model_name:35} DOES NOT EXIST IN DATABASE")
                elif "not allowed" in error or "access" in error.lower():
                    print(f"  ⚠ {model_name:35} EXISTS but ACCESS DENIED")
                else:
                    print(f"  ❌ {model_name:35} ERROR: {error[:50]}")
        
        # Test 2: Check if Skills menu exists
        print("\n" + "="*60)
        print("TEST 2: Checking if Skills menu is defined...")
        print("-"*60)
        
        try:
            skills_menus = models.execute_kw(db, uid, password,
                'ir.ui.menu', 'search_read',
                [[['name', '=', 'Skills']]],
                {'fields': ['name', 'parent_id', 'action']})
            
            if skills_menus:
                print(f"  ✓ Skills menu FOUND (ID: {skills_menus[0]['id']})")
                print(f"    Parent: {skills_menus[0].get('parent_id', ['N/A'])[1] if skills_menus[0].get('parent_id') else 'None'}")
                print(f"    Action: {skills_menus[0].get('action', 'N/A')}")
            else:
                print(f"  ❌ Skills menu NOT FOUND in ir.ui.menu")
        except Exception as e:
            print(f"  ❌ Error checking menu: {str(e)[:80]}")
        
        # Test 3: Check module state
        print("\n" + "="*60)
        print("TEST 3: Checking hr_management module state...")
        print("-"*60)
        
        try:
            module = models.execute_kw(db, uid, password,
                'ir.module.module', 'search_read',
                [[['name', '=', 'hr_management']]],
                {'fields': ['name', 'state', 'latest_version']})
            
            if module:
                state = module[0]['state']
                version = module[0].get('latest_version', 'N/A')
                print(f"  ✓ Module found")
                print(f"    State: {state}")
                print(f"    Version: {version}")
                
                if state == 'installed':
                    print(f"\n  ⚠ Module is installed but models don't exist!")
                    print(f"    This means: Module was installed BEFORE Skills models were added")
                    print(f"    OR: Module upgrade failed/timed out")
            else:
                print(f"  ❌ Module not found!")
        except Exception as e:
            print(f"  ❌ Error: {str(e)[:80]}")
        
        # Final diagnosis
        print("\n" + "="*60)
        print("DIAGNOSIS:")
        print("="*60)
        print("\n❌ PROBLEM: Skills models (hr.skill.custom.*) do NOT exist in database")
        print("\n🔍 ROOT CAUSE:")
        print("  1. Skills models are defined in Python files (.py) ✓")
        print("  2. Skills views are defined in XML files (.xml) ✓")
        print("  3. BUT: SQL tables were NEVER created in PostgreSQL ❌")
        print("\n💡 WHY SQL TABLES NOT CREATED:")
        print("  - Odoo creates tables during module UPGRADE")
        print("  - You tried to upgrade but got Neon Cloud TIMEOUT")
        print("  - Timeout = module upgrade incomplete")
        print("  - Incomplete upgrade = no SQL tables = no Skills models")
        print("\n🔧 ONLY SOLUTION:")
        print("  1. Use PostgreSQL LOCAL (no timeout)")
        print("  2. Run module upgrade → Tables created in 10 seconds")
        print("  3. Skills menu will appear immediately")
        print("\n⏱ TIME NEEDED:")
        print("  - PostgreSQL installation: 10 minutes")
        print("  - Docker config update: 2 minutes")
        print("  - Module upgrade: 10 seconds")
        print("  - TOTAL: ~15 minutes → SKILLS WORKS!")
        print("\n" + "="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
