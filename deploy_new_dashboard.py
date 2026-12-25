#!/usr/bin/env python3
"""Deploy innovative dashboard with charts"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🚀 Deploying INNOVATIVE Dashboard with Charts...")
print("=" * 60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Update view
    view_ids = models.execute_kw(db, uid, password,
        'ir.ui.view', 'search',
        [[('name', '=', 'hr.management.dashboard.form')]])
    
    if view_ids:
        new_arch = '''<form string="HR Dashboard" create="false" edit="false" delete="false">
    <sheet style="padding: 0; margin: 0;">
        <field name="dashboard_html" nolabel="1" widget="html"/>
    </sheet>
</form>'''
        
        models.execute_kw(db, uid, password,
            'ir.ui.view', 'write',
            [[view_ids[0]], {'arch': new_arch}])
        
        print(f"✅ View updated (ID: {view_ids[0]})")
    
    print("\n" + "=" * 60)
    print("✅ INNOVATIVE DASHBOARD READY!")
    print("=" * 60)
    print("\n⚠️  RESTART ODOO: docker restart odoo-rh-odoo-1")
    print("⏳ Wait 50 seconds")
    print("🌐 Then refresh browser and open Dashboard")
    print("\n🎨 New Features:")
    print("   ✨ Gradient background")
    print("   📊 Interactive charts (Chart.js)")
    print("   🎨 Modern card design")
    print("   📈 Department breakdown chart")
    print("   🏖️ Time off donut chart")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
