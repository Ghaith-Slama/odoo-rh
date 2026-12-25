#!/usr/bin/env python3
"""Create Dashboard as STATIC HTML PAGE - Direct web page access"""
import xmlrpc.client
from datetime import datetime, timedelta

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 CREATING STATIC HTML DASHBOARD...")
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
    
    # Create static HTML file
    print("\n📝 Creating static HTML file...")
    
    dashboard_html = f'''<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
    <title>HR Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 40px 20px;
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
</head>
<body>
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
        <a href="/web#action=&model=hr.employee&view_type=kanban" class="action-btn">
            <div class="action-icon">👥</div>
            <div class="action-text">Voir Employés</div>
        </a>
        <a href="/web#action=&model=hr.department&view_type=tree" class="action-btn">
            <div class="action-icon">🏢</div>
            <div class="action-text">Départements</div>
        </a>
        <a href="/web#action=&model=hr.leave&view_type=tree" class="action-btn">
            <div class="action-icon">📅</div>
            <div class="action-text">Congés</div>
        </a>
        <a href="/web#action=&model=hr.attendance&view_type=tree" class="action-btn">
            <div class="action-icon">⏰</div>
            <div class="action-text">Présences</div>
        </a>
    </div>
    
    <!-- Footer -->
    <div class="footer">
        <p>© 2026 Système RH | Powered by Odoo 17</p>
        <p style="margin-top: 10px; opacity: 0.8;">Dernière mise à jour: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
    </div>
</body>
</html>'''
    
    # Write HTML file
    with open('custom_addons/hr_management/static/dashboard.html', 'w', encoding='utf-8') as f:
        f.write(dashboard_html)
    
    print("   ✅ Created: custom_addons/hr_management/static/dashboard.html")
    
    # Find root menu
    print("\n🔧 Setting up Odoo menu...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id'], 'limit': 1}
    )
    
    if not root_menu:
        print("❌ HR Management root menu not found")
        exit(1)
    
    root_menu_id = root_menu[0]['id']
    
    # Delete old Dashboard menus
    old_menus = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]]
    )
    if old_menus:
        models.execute_kw(db, uid, password, 'ir.ui.menu', 'unlink', [old_menus])
    
    # Delete old actions
    old_actions = models.execute_kw(db, uid, password,
        'ir.actions.act_url', 'search',
        [[('name', 'like', '%Dashboard%')]]
    )
    if old_actions:
        models.execute_kw(db, uid, password, 'ir.actions.act_url', 'unlink', [old_actions])
    
    print("   ✅ Cleaned old items")
    
    # Create URL ACTION pointing to static HTML
    print("\n📝 Creating URL ACTION...")
    action_id = models.execute_kw(db, uid, password,
        'ir.actions.act_url', 'create',
        [{
            'name': '📊 HR Dashboard',
            'url': '/hr_management/static/dashboard.html',
            'target': 'self',
        }]
    )
    print(f"   ✅ URL Action: ID {action_id}")
    
    # Create menu
    print("\n🎯 Creating menu...")
    menu_id = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'create',
        [{
            'name': 'Dashboard',
            'parent_id': root_menu_id,
            'sequence': 1,
            'action': f'ir.actions.act_url,{action_id}',
        }]
    )
    print(f"   ✅ Menu: ID {menu_id}")
    
    print("\n" + "=" * 70)
    print("🎉 STATIC HTML DASHBOARD CREATED!")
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
    print("\n📁 File: custom_addons/hr_management/static/dashboard.html")
    print("🌐 URL: http://localhost:8069/hr_management/static/dashboard.html")
    print("\n🎯 REFRESH BROWSER (Ctrl+Shift+R) & Click Dashboard!")
    print("Perfect dashboard with animations! 🚀")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
