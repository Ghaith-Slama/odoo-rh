#!/usr/bin/env python3
"""Restore original Odoo-style dashboard with stat buttons"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🔄 Restoring original dashboard interface...")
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
    
    # New Odoo-style arch with stat buttons
    new_arch = '''<form string="HR Dashboard" create="false" edit="false" delete="false">
    <sheet>
        <div class="oe_title">
            <h1>HR Management Dashboard</h1>
            <p>Overview of your human resources</p>
        </div>
        
        <group>
            <group string="Employees &amp; Organization">
                <button name="action_view_employees" type="object" 
                        class="oe_stat_button" icon="fa-users">
                    <div class="o_field_widget o_stat_info">
                        <span class="o_stat_value">
                            <field name="total_employees" widget="statinfo"/>
                        </span>
                        <span class="o_stat_text">Total Employees</span>
                    </div>
                </button>
                <button name="action_view_departments" type="object" 
                        class="oe_stat_button" icon="fa-building">
                    <div class="o_field_widget o_stat_info">
                        <span class="o_stat_value">
                            <field name="total_departments" widget="statinfo"/>
                        </span>
                        <span class="o_stat_text">Departments</span>
                    </div>
                </button>
            </group>
            
            <group string="Attendance (Last 30 days)">
                <label for="attendance_count" string="Total Records"/>
                <field name="attendance_count" readonly="1"/>
                <label for="attendance_hours" string="Total Hours Worked"/>
                <field name="attendance_hours" widget="float_time" readonly="1"/>
            </group>
        </group>
    </sheet>
</form>'''
    
    # Update the view
    print("\n🔧 Updating view architecture...")
    models.execute_kw(db, uid, password,
        'ir.ui.view', 'write',
        [[view_ids[0]], {'arch': new_arch}])
    
    print("✅ View updated!")
    
    print("\n" + "=" * 60)
    print("✅ DASHBOARD RESTORED TO ODOO STYLE!")
    print("=" * 60)
    print("\n⚠️  IMPORTANT: Restart Odoo container")
    print("   Run: docker restart odoo-rh-odoo-1")
    print("\n🌐 Then:")
    print("   1. REFRESH browser (F5)")
    print("   2. Click: HR Management → Dashboard")
    print("   3. Should show Odoo stat buttons with data!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
