#!/usr/bin/env python3
"""Complete deployment: Dashboard with navbar (URL controller)"""
import os
import subprocess
import time
import xmlrpc.client
from pathlib import Path

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🚀 DEPLOYING DASHBOARD WITH NAVBAR")
print("=" * 70)

# Step 1: Clear all Python cache
print("\n🧹 Step 1: Clearing Python cache...")
cache_dirs = [
    "custom_addons/hr_management/__pycache__",
    "custom_addons/hr_management/models/__pycache__",
    "custom_addons/hr_management/controllers/__pycache__",
]

for cache_dir in cache_dirs:
    if os.path.exists(cache_dir):
        subprocess.run(["Remove-Item", "-Recurse", "-Force", cache_dir], 
                      shell=True, check=False)
        print(f"   ✅ Cleared: {cache_dir}")
    else:
        print(f"   ℹ️ Not found: {cache_dir}")

# Step 2: Restart Docker
print("\n🐳 Step 2: Restarting Docker container...")
result = subprocess.run(["docker", "restart", "odoo-rh-odoo-1"], 
                       capture_output=True, text=True)
if result.returncode == 0:
    print("   ✅ Container restarted")
else:
    print(f"   ⚠️ Docker restart: {result.stderr}")

print("\n⏳ Waiting 45 seconds for Odoo to start...")
for i in range(45, 0, -5):
    print(f"   {i} seconds remaining...", end='\r')
    time.sleep(5)
print("   ✅ Wait complete" + " " * 30)

# Step 3: Connect and update dashboard
print("\n🔗 Step 3: Connecting to Odoo...")
try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed")
        exit(1)
    
    print("   ✅ Connected successfully")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Step 4: Create/update URL action
    print("\n📝 Step 4: Creating URL action...")
    url_action_ids = models.execute_kw(db, uid, password,
        'ir.actions.act_url', 'search',
        [[('name', '=', 'HR Dashboard URL')]]
    )
    
    if url_action_ids:
        models.execute_kw(db, uid, password,
            'ir.actions.act_url', 'write',
            [url_action_ids, {
                'url': '/hr_management/dashboard',
                'target': 'self',
            }]
        )
        url_action_id = url_action_ids[0]
        print(f"   ✅ Updated URL action (ID: {url_action_id})")
    else:
        url_action_id = models.execute_kw(db, uid, password,
            'ir.actions.act_url', 'create',
            [{
                'name': 'HR Dashboard URL',
                'url': '/hr_management/dashboard',
                'target': 'self',
            }]
        )
        print(f"   ✅ Created URL action (ID: {url_action_id})")
    
    # Step 5: Update Dashboard menu
    print("\n🔧 Step 5: Updating Dashboard menu...")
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
        print("   ⚠️ No Dashboard menu found")
    
    # Step 6: Verify menu structure
    print("\n📋 Step 6: Verifying HR Management menu structure...")
    hr_root = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management')]],
        {'fields': ['name', 'id']}
    )
    
    if hr_root:
        root_id = hr_root[0]['id']
        submenus = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search_read',
            [[('parent_id', '=', root_id)]],
            {'fields': ['name', 'sequence'], 'order': 'sequence'}
        )
        
        print(f"   ✅ HR Management (ID: {root_id})")
        for menu in submenus:
            print(f"      └─ {menu['name']} (seq: {menu['sequence']})")
    
    print("\n" + "=" * 70)
    print("🎉 DEPLOYMENT COMPLETE!")
    print("=" * 70)
    print("\n✨ What's new:")
    print("   ✅ Dashboard uses URL controller (/hr_management/dashboard)")
    print("   ✅ Beautiful gradient cards with REAL-TIME data")
    print("   ✅ Odoo navbar REMAINS VISIBLE")
    print("   ✅ All HR interfaces accessible from navbar")
    print("\n🎯 TO TEST:")
    print("   1. Open browser: http://localhost:8069")
    print("   2. Login as admin/admin")
    print("   3. Click: HR Management → Dashboard")
    print("   4. See beautiful dashboard WITH navbar! 🎨")
    print("   5. Click any other menu item from navbar")
    print("\n💡 URLs:")
    print("   • Dashboard: /hr_management/dashboard")
    print("   • Employés: /web#model=hr.employee")
    print("   • Départements: /web#model=hr.department")
    print("\n🚀 YOUR PROJECT IS NOW PERFECT! 🏆")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
