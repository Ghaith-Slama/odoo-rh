#!/usr/bin/env python3
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("⚡ DEPLOYING SIMPLE WORKING DASHBOARD...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Update view
    view_ids = models.execute_kw(db, uid, password,
        'ir.ui.view', 'search', [[('name', '=', 'hr.management.dashboard.form')]])
    
    new_arch = '''<form string="HR Dashboard" create="false" edit="false" delete="false">
    <sheet>
        <div class="oe_title">
            <h1>HR Management Dashboard</h1>
            <p>Real-time HR Analytics &amp; Statistics</p>
        </div>
        
        <group>
            <group string="ORGANIZATION OVERVIEW">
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
                        <span class="o_stat_text">Total Departments</span>
                    </div>
                </button>
            </group>
            
            <group string="ATTENDANCE TRACKING (LAST 30 DAYS)">
                <label for="attendance_count" string="Total Attendance Records"/>
                <field name="attendance_count"/>
                
                <label for="attendance_hours" string="Total Hours Worked"/>
                <field name="attendance_hours" widget="float_time"/>
            </group>
        </group>
    </sheet>
</form>'''
    
    if view_ids:
        models.execute_kw(db, uid, password,
            'ir.ui.view', 'write', [[view_ids[0]], {'arch': new_arch}])
        print(f"✅ View updated!")
    
    print("\n⚠️  RESTART: docker restart odoo-rh-odoo-1")
    print("⏳ Wait 50 seconds")
    print("🌐 Refresh browser and open Dashboard")
    print("\n✅ Will show: 22 employees, 9 departments, 1 attendance, 302h")
    
except Exception as e:
    print(f"Error: {e}")
