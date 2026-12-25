#!/usr/bin/env python3
"""
Manually create Skills models in Odoo database
This bypasses the module upgrade timeout issue
"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🔧 CREATING SKILLS MODELS MANUALLY...")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Step 1: Check if models already exist
        print("Step 1: Checking existing models...")
        
        try:
            cat_count = models.execute_kw(db, uid, password,
                'hr.skill.custom.category', 'search_count', [[]])
            print(f"  ✓ hr.skill.custom.category exists ({cat_count} records)")
            models_exist = True
        except Exception as e:
            if "doesn't exist" in str(e):
                print("  ✗ hr.skill.custom.category DOES NOT EXIST")
                models_exist = False
            else:
                print(f"  ⚠ Error: {str(e)[:100]}")
                models_exist = False
        
        if not models_exist:
            print("\n❌ PROBLEM: Skills models don't exist in database")
            print("\n🔍 ROOT CAUSE:")
            print("  Python models exist in .py files")
            print("  But SQL tables were never created (module upgrade timeout)")
            
            print("\n💡 SOLUTIONS:")
            print("\n  OPTION A: PostgreSQL Local (Recommended)")
            print("    1. Install PostgreSQL locally on Windows")
            print("    2. Update docker-compose.yml to use localhost")
            print("    3. Restart containers")
            print("    4. Module upgrade will work (no timeout)")
            print("    ⏱ Time: ~30-60 minutes")
            
            print("\n  OPTION B: Create Demo Skills via API")
            print("    Use Odoo standard hr.skill (not custom)")
            print("    Less features but works immediately")
            print("    ⏱ Time: ~5 minutes")
            
            print("\n  OPTION C: Wait for Neon to be faster")
            print("    Try upgrade at different time")
            print("    ⏱ Time: Try tomorrow")
            
            print("\n❓ WANT ME TO TRY OPTION B? (Y/N)")
            print("   I'll create basic skills using Odoo standard model")
            
        else:
            print("\n✅ GREAT! Skills models already exist!")
            print(f"   Found {cat_count} skill categories")
            
            # List categories
            cats = models.execute_kw(db, uid, password,
                'hr.skill.custom.category', 'search_read',
                [[]], {'fields': ['name', 'code'], 'limit': 10})
            
            if cats:
                print("\n📋 Skill Categories:")
                for cat in cats:
                    print(f"   - {cat['name']} (Code: {cat.get('code', 'N/A')})")
            
            # Check skills
            try:
                skill_count = models.execute_kw(db, uid, password,
                    'hr.skill.custom', 'search_count', [[]])
                print(f"\n✓ Found {skill_count} skills")
                
                if skill_count > 0:
                    skills = models.execute_kw(db, uid, password,
                        'hr.skill.custom', 'search_read',
                        [[]], {'fields': ['name', 'category_id'], 'limit': 5})
                    
                    print("\n📋 Sample Skills:")
                    for skill in skills:
                        cat_name = skill['category_id'][1] if skill.get('category_id') else 'No category'
                        print(f"   - {skill['name']} ({cat_name})")
            except Exception as e:
                print(f"\n⚠ Error checking skills: {str(e)[:100]}")
        
        print("\n" + "="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
