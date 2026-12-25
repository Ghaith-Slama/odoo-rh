#!/usr/bin/env python3
"""Force update dashboard view in database"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🔄 Force updating dashboard view...")
print("=" * 60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find the dashboard view
    view_ids = models.execute_kw(db, uid, password,
        'ir.ui.view', 'search',
        [[('name', '=', 'hr.management.dashboard.form')]])
    
    if not view_ids:
        print("❌ Dashboard view not found!")
        exit(1)
    
    print(f"✅ Found view ID: {view_ids[0]}")
    
    # New simplified arch (HTML only - no XML declaration)
    new_arch = '''<form string="HR Dashboard" create="false" edit="false" delete="false">
    <sheet>
        <field name="dashboard_html" nolabel="1" widget="html"/>
    </sheet>
</form>'''
    
    # Update the view
    print("\n🔧 Updating view architecture...")
    models.execute_kw(db, uid, password,
        'ir.ui.view', 'write',
        [[view_ids[0]], {'arch': new_arch}])
    
    print("✅ View updated!")
    
    # Clear view cache
    print("\n🗑️  Clearing view cache...")
    models.execute_kw(db, uid, password,
        'ir.ui.view', 'clear_caches', [[]])
    
    print("✅ Cache cleared!")
    
    print("\n" + "=" * 60)
    print("✅ DASHBOARD VIEW UPDATED!")
    print("=" * 60)
    print("\n🌐 NOW TRY AGAIN:")
    print("   1. REFRESH browser page (F5 or Ctrl+R)")
    print("   2. Or clear browser cache (Ctrl+Shift+Delete)")
    print("   3. Navigate: HR Management → Dashboard")
    print("   4. Should show HTML dashboard without errors!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
