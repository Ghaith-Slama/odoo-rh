#!/usr/bin/env python3
"""Update Dashboard menu to point to URL controller (keeps navbar!)"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎯 UPDATING DASHBOARD TO URL ACTION (WITH NAVBAR)...")
print("=" * 70)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print("✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Step 1: Create or update URL action for dashboard
    print("\n📝 Creating URL action for dashboard...")
    
    # Search for existing URL action
    url_action_ids = models.execute_kw(db, uid, password,
        'ir.actions.act_url', 'search',
        [[('name', '=', 'HR Dashboard URL')]]
    )
    
    if url_action_ids:
        # Update existing
        models.execute_kw(db, uid, password,
            'ir.actions.act_url', 'write',
            [url_action_ids, {
                'url': '/hr_management/dashboard',
                'target': 'self',
            }]
        )
        url_action_id = url_action_ids[0]
        print(f"   ✅ Updated existing URL action ID: {url_action_id}")
    else:
        # Create new
        url_action_id = models.execute_kw(db, uid, password,
            'ir.actions.act_url', 'create',
            [{
                'name': 'HR Dashboard URL',
                'url': '/hr_management/dashboard',
                'target': 'self',
            }]
        )
        print(f"   ✅ Created new URL action ID: {url_action_id}")
    
    # Step 2: Update Dashboard menu to use URL action
    print("\n🔧 Updating Dashboard menu...")
    dashboard_menus = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard')]]
    )
    
    if dashboard_menus:
        for menu_id in dashboard_menus:
            models.execute_kw(db, uid, password,
                'ir.ui.menu', 'write',
                [[menu_id], {
                    'action': f'ir.actions.act_url,{url_action_id}',
                }]
            )
        print(f"   ✅ Updated {len(dashboard_menus)} Dashboard menu(s)")
    else:
        print("   ⚠️ No Dashboard menu found - will be created on module upgrade")
    
    print("\n" + "=" * 70)
    print("🎉 DASHBOARD MENU UPDATED!")
    print("=" * 70)
    print("\n✅ Configuration:")
    print("   • Dashboard now uses URL action")
    print("   • URL: /hr_management/dashboard")
    print("   • Target: self (keeps Odoo navbar!)")
    print("\n🔄 IMPORTANT: You need to upgrade the module:")
    print("   1. Clear cache: Remove-Item -Recurse -Force custom_addons/hr_management/__pycache__")
    print("   2. Clear models cache:")
    print("      Remove-Item -Recurse -Force custom_addons/hr_management/models/__pycache__")
    print("   3. Clear controllers cache:")
    print("      Remove-Item -Recurse -Force custom_addons/hr_management/controllers/__pycache__")
    print("   4. Restart: docker restart odoo-rh-odoo-1")
    print("   5. Wait 45 seconds")
    print("   6. Upgrade module via Apps (or run upgrade script)")
    print("\n💡 After upgrade:")
    print("   • Click HR Management → Dashboard")
    print("   • Beautiful gradient cards with NAVBAR! 🎨")
    print("   • All interfaces accessible from navbar")
    print("\n✨ PERFECT SOLUTION! 🚀")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
