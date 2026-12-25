#!/usr/bin/env python3
"""Complete rebuild of dashboard"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("=" * 80)
print("COMPLETE DASHBOARD REBUILD")
print("=" * 80)

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Step 1: Delete ALL dashboard views
print("\n1. Deleting all dashboard views...")
view_ids = models.execute_kw(db, uid, password,
    'ir.ui.view', 'search',
    [[('model', '=', 'hr.management.dashboard')]])
if view_ids:
    models.execute_kw(db, uid, password,
        'ir.ui.view', 'unlink', [view_ids])
    print(f"   ✅ Deleted {len(view_ids)} views")

# Step 2: Create SIMPLE view without save button
print("\n2. Creating new dashboard view...")

view_arch = """<?xml version="1.0"?>
<form string="HR Dashboard">
    <sheet>
        <style>
            .kpi-card { 
                border-radius: 20px; 
                padding: 30px; 
                margin: 10px; 
                box-shadow: 0 15px 35px rgba(0,0,0,0.15); 
                transition: transform 0.3s; 
            }
            .kpi-card:hover { transform: translateY(-10px); }
            .kpi-value { font-size: 56px; font-weight: 900; color: white; margin: 0; }
            .kpi-label { font-size: 16px; font-weight: 600; color: rgba(255,255,255,0.95); margin-top: 10px; text-transform: uppercase; }
            .kpi-icon { font-size: 60px; margin-bottom: 10px; }
        </style>
        
        <div style="text-align: center; margin-bottom: 40px; padding: 30px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px;">
            <h1 style="color: white; font-size: 48px; font-weight: 900; margin: 0;">📊 HR DASHBOARD</h1>
        </div>
        
        <div class="row">
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                    <div class="kpi-icon">👥</div>
                    <div class="kpi-value"><field name="total_employees" readonly="1"/></div>
                    <div class="kpi-label">Total Employees</div>
                </div>
            </div>
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);">
                    <div class="kpi-icon">✅</div>
                    <div class="kpi-value"><field name="active_employees" readonly="1"/></div>
                    <div class="kpi-label">Active</div>
                </div>
            </div>
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);">
                    <div class="kpi-icon">🏢</div>
                    <div class="kpi-value"><field name="total_departments" readonly="1"/></div>
                    <div class="kpi-label">Departments</div>
                </div>
            </div>
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);">
                    <div class="kpi-icon">📅</div>
                    <div class="kpi-value"><field name="approved_leaves" readonly="1"/></div>
                    <div class="kpi-label">Leaves</div>
                </div>
            </div>
        </div>
        
        <div class="row" style="margin-top: 20px;">
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #ffc107 0%, #ff9800 100%);">
                    <div class="kpi-icon">🏖️</div>
                    <div class="kpi-value"><field name="employees_on_leave" readonly="1"/></div>
                    <div class="kpi-label">On Leave</div>
                </div>
            </div>
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);">
                    <div class="kpi-icon">❌</div>
                    <div class="kpi-value"><field name="inactive_employees" readonly="1"/></div>
                    <div class="kpi-label">Inactive</div>
                </div>
            </div>
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #9b59b6 0%, #8e44ad 100%);">
                    <div class="kpi-icon">📋</div>
                    <div class="kpi-value"><field name="attendance_count" readonly="1"/></div>
                    <div class="kpi-label">Attendance</div>
                </div>
            </div>
            <div class="col-lg-3">
                <div class="kpi-card" style="background: linear-gradient(135deg, #1abc9c 0%, #16a085 100%);">
                    <div class="kpi-icon">⏰</div>
                    <div class="kpi-value"><field name="attendance_hours" widget="float_time" readonly="1"/></div>
                    <div class="kpi-label">Hours</div>
                </div>
            </div>
        </div>
        
        <div style="margin-top: 40px;">
            <div class="row">
                <div class="col-md-3">
                    <button name="action_view_employees" type="object" class="btn btn-lg btn-block" style="background: #667eea; color: white; border: none; border-radius: 15px; padding: 20px; font-weight: 700;">👥 Employees</button>
                </div>
                <div class="col-md-3">
                    <button name="action_view_departments" type="object" class="btn btn-lg btn-block" style="background: #3498db; color: white; border: none; border-radius: 15px; padding: 20px; font-weight: 700;">🏢 Departments</button>
                </div>
                <div class="col-md-3">
                    <button name="action_view_leaves" type="object" class="btn btn-lg btn-block" style="background: #f39c12; color: white; border: none; border-radius: 15px; padding: 20px; font-weight: 700;">📅 Time Off</button>
                </div>
                <div class="col-md-3">
                    <button name="action_view_attendances" type="object" class="btn btn-lg btn-block" style="background: #9b59b6; color: white; border: none; border-radius: 15px; padding: 20px; font-weight: 700;">⏰ Attendance</button>
                </div>
            </div>
        </div>
    </sheet>
</form>"""

new_view_id = models.execute_kw(db, uid, password,
    'ir.ui.view', 'create', [{
        'name': 'hr.dashboard.final',
        'model': 'hr.management.dashboard',
        'type': 'form',
        'mode': 'primary',
        'arch': view_arch,
        'priority': 1,
    }])
print(f"   ✅ Created view ID: {new_view_id}")

# Step 3: Update server action
print("\n3. Updating server action...")
action_ids = models.execute_kw(db, uid, password,
    'ir.actions.server', 'search',
    [[('name', 'ilike', 'dashboard')]])

if action_ids:
    new_code = f"""
# Create new dashboard (computed fields will auto-calculate)
dashboard = model.create({{'name': 'HR Dashboard'}})

# Open with specific view
action = {{
    'type': 'ir.actions.act_window',
    'name': 'HR Dashboard',
    'res_model': 'hr.management.dashboard',
    'res_id': dashboard.id,
    'view_mode': 'form',
    'view_id': {new_view_id},
    'target': 'current',
    'flags': {{'mode': 'readonly'}},
}}
"""
    
    models.execute_kw(db, uid, password,
        'ir.actions.server', 'write',
        [[action_ids[0]], {'code': new_code}])
    print(f"   ✅ Updated action ID: {action_ids[0]}")

print("\n" + "=" * 80)
print("🎉 COMPLETE REBUILD DONE!")
print("=" * 80)
print("\nChanges:")
print("  - Deleted all old views")
print("  - Created new simple view (no save button, no header)")
print("  - Updated server action with readonly flag")
print("  - View ID:", new_view_id)
print("\nRESTART ODOO:")
print("  docker restart odoo-rh-odoo-1")
print("\nThen test in browser!")
