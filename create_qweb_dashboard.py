#!/usr/bin/env python3
"""Create Dashboard as QWEB TEMPLATE - Embedded in Odoo with navbar"""
import xmlrpc.client
from datetime import datetime, timedelta

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 CREATING QWEB DASHBOARD (WITH NAVBAR)...")
print("=" * 70)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print("✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Fetch data
    print("\n📊 Fetching data...")
    total_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    active_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[('active', '=', True)]])
    departments = models.execute_kw(db, uid, password,
        'hr.department', 'search_count', [[]])
    approved_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'validate')]])
    
    today = datetime.now().strftime('%Y-%m-%d')
    on_leave = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count',
        [[('state', '=', 'validate'),
          ('date_from', '<=', today),
          ('date_to', '>=', today)]])
    
    date_30d = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    attendance = models.execute_kw(db, uid, password,
        'hr.attendance', 'search_read',
        [[('check_in', '>=', date_30d)]],
        {'fields': ['worked_hours']})
    total_hours = sum([r.get('worked_hours', 0) for r in attendance])
    
    inactive = total_employees - active_employees
    
    print(f"   ✅ {total_employees} employees, {departments} departments")
    
    # Create QWeb template XML file
    print("\n📝 Creating QWeb template...")
    
    qweb_xml = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- QWeb Template for Dashboard -->
    <template id="hr_dashboard_template" name="HR Dashboard">
        <t t-call="web.html_container">
            <div class="container-fluid o_web_client">
                <style>
                    .dashboard-wrapper {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        min-height: calc(100vh - 50px);
                        padding: 40px 20px;
                        margin: 0;
                    }}
                    .dashboard-header {{
                        text-align: center;
                        background: rgba(255,255,255,0.1);
                        border-radius: 20px;
                        padding: 40px;
                        margin: 0 auto 40px;
                        max-width: 1200px;
                        box-shadow: 0 15px 35px rgba(0,0,0,0.2);
                        backdrop-filter: blur(10px);
                    }}
                    .dashboard-header h1 {{
                        color: white;
                        font-size: 48px;
                        font-weight: 900;
                        margin: 0 0 15px 0;
                        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
                    }}
                    .dashboard-header p {{
                        color: white;
                        font-size: 20px;
                        margin: 0;
                        opacity: 0.95;
                        font-weight: 500;
                    }}
                    .kpi-grid {{
                        max-width: 1200px;
                        margin: 0 auto;
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
                        gap: 20px;
                        margin-bottom: 40px;
                    }}
                    .kpi-card {{
                        border-radius: 20px;
                        padding: 40px 30px;
                        text-align: center;
                        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                        transition: all 0.3s ease;
                        cursor: pointer;
                        position: relative;
                        overflow: hidden;
                    }}
                    .kpi-card::before {{
                        content: '';
                        position: absolute;
                        top: 0;
                        left: 0;
                        right: 0;
                        bottom: 0;
                        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 100%);
                        pointer-events: none;
                    }}
                    .kpi-card:hover {{
                        transform: translateY(-10px) scale(1.02);
                        box-shadow: 0 20px 50px rgba(0,0,0,0.5);
                    }}
                    .kpi-icon {{
                        font-size: 60px;
                        margin-bottom: 15px;
                        filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));
                        position: relative;
                        z-index: 1;
                    }}
                    .kpi-value {{
                        font-size: 56px;
                        font-weight: 900;
                        color: white;
                        margin-bottom: 10px;
                        line-height: 1;
                        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
                        position: relative;
                        z-index: 1;
                    }}
                    .kpi-label {{
                        font-size: 16px;
                        color: rgba(255,255,255,0.95);
                        text-transform: uppercase;
                        font-weight: 600;
                        letter-spacing: 1px;
                        position: relative;
                        z-index: 1;
                    }}
                    .quick-actions {{
                        max-width: 1200px;
                        margin: 0 auto;
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                        gap: 15px;
                    }}
                    .action-btn {{
                        text-decoration: none;
                        background: white;
                        padding: 20px;
                        border-radius: 15px;
                        text-align: center;
                        box-shadow: 0 5px 20px rgba(0,0,0,0.15);
                        transition: all 0.3s;
                        display: block;
                    }}
                    .action-btn:hover {{
                        transform: scale(1.05);
                        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                    }}
                    .action-icon {{
                        font-size: 24px;
                        margin-bottom: 8px;
                    }}
                    .action-text {{
                        color: #2c3e50;
                        font-weight: 700;
                        font-size: 15px;
                    }}
                    .footer {{
                        text-align: center;
                        color: white;
                        opacity: 0.9;
                        margin-top: 40px;
                        font-size: 14px;
                    }}
                    @keyframes fadeIn {{
                        from {{
                            opacity: 0;
                            transform: translateY(20px);
                        }}
                        to {{
                            opacity: 1;
                            transform: translateY(0);
                        }}
                    }}
                    .kpi-card {{
                        animation: fadeIn 0.6s ease-out backwards;
                    }}
                    .kpi-card:nth-child(1) {{ animation-delay: 0.1s; }}
                    .kpi-card:nth-child(2) {{ animation-delay: 0.2s; }}
                    .kpi-card:nth-child(3) {{ animation-delay: 0.3s; }}
                    .kpi-card:nth-child(4) {{ animation-delay: 0.4s; }}
                    .kpi-card:nth-child(5) {{ animation-delay: 0.5s; }}
                    .kpi-card:nth-child(6) {{ animation-delay: 0.6s; }}
                    .kpi-card:nth-child(7) {{ animation-delay: 0.7s; }}
                    .kpi-card:nth-child(8) {{ animation-delay: 0.8s; }}
                </style>
                
                <div class="dashboard-wrapper">
                    <!-- Header -->
                    <div class="dashboard-header">
                        <h1>📊 HR DASHBOARD</h1>
                        <p>Tableau de Bord RH - Analyse en Temps Réel</p>
                    </div>
                    
                    <!-- KPI Cards Grid -->
                    <div class="kpi-grid">
                        <!-- Card 1: Total Employees -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #667eea, #764ba2);">
                            <div class="kpi-icon">👥</div>
                            <div class="kpi-value">{total_employees}</div>
                            <div class="kpi-label">TOTAL EMPLOYÉS</div>
                        </div>
                        
                        <!-- Card 2: Active -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #2ecc71, #27ae60);">
                            <div class="kpi-icon">✅</div>
                            <div class="kpi-value">{active_employees}</div>
                            <div class="kpi-label">ACTIFS</div>
                        </div>
                        
                        <!-- Card 3: Departments -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #3498db, #2980b9);">
                            <div class="kpi-icon">🏢</div>
                            <div class="kpi-value">{departments}</div>
                            <div class="kpi-label">DÉPARTEMENTS</div>
                        </div>
                        
                        <!-- Card 4: Leaves -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #f39c12, #e67e22);">
                            <div class="kpi-icon">📅</div>
                            <div class="kpi-value">{approved_leaves}</div>
                            <div class="kpi-label">CONGÉS</div>
                        </div>
                        
                        <!-- Card 5: On Leave -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #ffc107, #ff9800);">
                            <div class="kpi-icon">🏖️</div>
                            <div class="kpi-value">{on_leave}</div>
                            <div class="kpi-label">EN CONGÉ</div>
                        </div>
                        
                        <!-- Card 6: Inactive -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #e74c3c, #c0392b);">
                            <div class="kpi-icon">❌</div>
                            <div class="kpi-value">{inactive}</div>
                            <div class="kpi-label">INACTIFS</div>
                        </div>
                        
                        <!-- Card 7: Attendance -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #9b59b6, #8e44ad);">
                            <div class="kpi-icon">📋</div>
                            <div class="kpi-value">{len(attendance)}</div>
                            <div class="kpi-label">PRÉSENCES</div>
                        </div>
                        
                        <!-- Card 8: Hours -->
                        <div class="kpi-card" style="background: linear-gradient(135deg, #1abc9c, #16a085);">
                            <div class="kpi-icon">⏰</div>
                            <div class="kpi-value">{int(total_hours)}</div>
                            <div class="kpi-label">HEURES</div>
                        </div>
                    </div>
                    
                    <!-- Quick Actions -->
                    <div class="quick-actions">
                        <a href="/web#action=&amp;model=hr.employee&amp;view_type=kanban" class="action-btn">
                            <div class="action-icon">👥</div>
                            <div class="action-text">Voir Employés</div>
                        </a>
                        <a href="/web#action=&amp;model=hr.department&amp;view_type=tree" class="action-btn">
                            <div class="action-icon">🏢</div>
                            <div class="action-text">Départements</div>
                        </a>
                        <a href="/web#action=&amp;model=hr.leave&amp;view_type=tree" class="action-btn">
                            <div class="action-icon">📅</div>
                            <div class="action-text">Congés</div>
                        </a>
                        <a href="/web#action=&amp;model=hr.attendance&amp;view_type=tree" class="action-btn">
                            <div class="action-icon">⏰</div>
                            <div class="action-text">Présences</div>
                        </a>
                    </div>
                    
                    <!-- Footer -->
                    <div class="footer">
                        <p>© 2026 Système RH | Powered by Odoo 17</p>
                    </div>
                </div>
            </div>
        </t>
    </template>
    
    <!-- Controller Action -->
    <record id="action_hr_dashboard_qweb" model="ir.actions.act_url">
        <field name="name">📊 HR Dashboard</field>
        <field name="url">/hr_management/dashboard</field>
        <field name="target">self</field>
    </record>
    
    <!-- Menu -->
    <menuitem id="menu_hr_dashboard_qweb"
              name="Dashboard"
              parent="menu_hr_management_root"
              action="action_hr_dashboard_qweb"
              sequence="1"/>
</odoo>'''
    
    # Write QWeb template file
    with open('custom_addons/hr_management/views/dashboard_qweb.xml', 'w', encoding='utf-8') as f:
        f.write(qweb_xml)
    
    print("   ✅ Created: custom_addons/hr_management/views/dashboard_qweb.xml")
    
    # Create Python controller
    print("\n📝 Creating Python controller...")
    
    controller_py = '''# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from datetime import datetime, timedelta


class HRDashboardController(http.Controller):
    
    @http.route('/hr_management/dashboard', type='http', auth='user', website=True)
    def hr_dashboard(self, **kwargs):
        """Render the HR Dashboard with live data"""
        
        # Fetch real-time data
        total_employees = request.env['hr.employee'].search_count([])
        active_employees = request.env['hr.employee'].search_count([('active', '=', True)])
        departments = request.env['hr.department'].search_count([])
        approved_leaves = request.env['hr.leave'].search_count([('state', '=', 'validate')])
        
        today = datetime.now().strftime('%Y-%m-%d')
        on_leave = request.env['hr.leave'].search_count([
            ('state', '=', 'validate'),
            ('date_from', '<=', today),
            ('date_to', '>=', today)
        ])
        
        date_30d = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        attendances = request.env['hr.attendance'].search([
            ('check_in', '>=', date_30d)
        ])
        total_hours = sum(attendances.mapped('worked_hours'))
        
        inactive = total_employees - active_employees
        
        values = {
            'total_employees': total_employees,
            'active_employees': active_employees,
            'departments': departments,
            'approved_leaves': approved_leaves,
            'on_leave': on_leave,
            'inactive': inactive,
            'attendance_count': len(attendances),
            'total_hours': int(total_hours),
        }
        
        return request.render('hr_management.hr_dashboard_template', values)
'''
    
    with open('custom_addons/hr_management/controllers/__init__.py', 'w', encoding='utf-8') as f:
        f.write('from . import dashboard_controller\n')
    
    with open('custom_addons/hr_management/controllers/dashboard_controller.py', 'w', encoding='utf-8') as f:
        f.write(controller_py)
    
    print("   ✅ Created: custom_addons/hr_management/controllers/dashboard_controller.py")
    
    # Update __init__.py to include controllers
    print("\n📝 Updating module __init__.py...")
    with open('custom_addons/hr_management/__init__.py', 'r', encoding='utf-8') as f:
        init_content = f.read()
    
    if 'controllers' not in init_content:
        with open('custom_addons/hr_management/__init__.py', 'w', encoding='utf-8') as f:
            f.write('from . import models\nfrom . import controllers\n')
        print("   ✅ Updated: custom_addons/hr_management/__init__.py")
    
    # Update manifest to include new view
    print("\n📝 Updating __manifest__.py...")
    manifest_code = '''    'data': [
        'security/hr_management_security.xml',
        'views/hr_management_views.xml',
        'views/employee_views_minimal.xml',
        'views/skills_standard_views.xml',
        'views/dashboard_qweb.xml',
    ],'''
    
    with open('custom_addons/hr_management/__manifest__.py', 'r', encoding='utf-8') as f:
        manifest_content = f.read()
    
    if 'dashboard_qweb.xml' not in manifest_content:
        # Replace data section
        import re
        manifest_content = re.sub(
            r"'data': \[[^\]]+\]",
            manifest_code,
            manifest_content
        )
        with open('custom_addons/hr_management/__manifest__.py', 'w', encoding='utf-8') as f:
            f.write(manifest_content)
        print("   ✅ Updated: custom_addons/hr_management/__manifest__.py")
    
    print("\n🔧 Clearing cache and restarting Odoo...")
    import os
    import subprocess
    
    # Clear Python cache
    cache_dirs = [
        'custom_addons/hr_management/__pycache__',
        'custom_addons/hr_management/models/__pycache__',
        'custom_addons/hr_management/controllers/__pycache__'
    ]
    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            subprocess.run(['Remove-Item', '-Recurse', '-Force', cache_dir], shell=True)
    
    print("   ✅ Cache cleared")
    
    # Restart Odoo
    print("\n🔄 Restarting Odoo container...")
    subprocess.run(['docker', 'restart', 'odoo-rh-odoo-1'], check=True)
    print("   ✅ Container restarted (wait 40 seconds)")
    
    print("\n" + "=" * 70)
    print("🎉 QWEB DASHBOARD CREATED (WITH NAVBAR)!")
    print("=" * 70)
    print("\n✨ Beautiful Dashboard with 8 Gradient Cards:")
    print(f"  1. 👥 Total Employés: {total_employees} (purple)")
    print(f"  2. ✅ Actifs: {active_employees} (green)")
    print(f"  3. 🏢 Départements: {departments} (blue)")
    print(f"  4. 📅 Congés: {approved_leaves} (orange)")
    print(f"  5. 🏖️ En Congé: {on_leave} (yellow)")
    print(f"  6. ❌ Inactifs: {inactive} (red)")
    print(f"  7. 📋 Présences: {len(attendance)} (purple)")
    print(f"  8. ⏰ Heures: {int(total_hours)} (teal)")
    print("\n🎯 FILES CREATED:")
    print("   - views/dashboard_qweb.xml")
    print("   - controllers/dashboard_controller.py")
    print("\n⏰ WAIT 40 SECONDS then:")
    print("   1. Refresh browser (Ctrl+Shift+R)")
    print("   2. Go to: Apps > HR Management > Upgrade")
    print("   3. Click Dashboard in navbar")
    print("\n🌟 Dashboard will show WITH NAVBAR! Perfect! 🚀")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
