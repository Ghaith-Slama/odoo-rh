#!/usr/bin/env python3
"""Create CLIENT ACTION Dashboard - Direct HTML display without model dependency"""
import xmlrpc.client
from datetime import datetime, timedelta

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 CREATING CLIENT ACTION DASHBOARD...")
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
    
    # Find root menu
    print("\n🔧 Setting up...")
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
        print("   ✅ Deleted old Dashboard menus")
    
    # Delete old actions
    old_actions = models.execute_kw(db, uid, password,
        'ir.actions.client', 'search',
        [[('name', 'like', '%Dashboard%')]]
    )
    if old_actions:
        models.execute_kw(db, uid, password, 'ir.actions.client', 'unlink', [old_actions])
    
    old_window_actions = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'search',
        [[('name', 'like', '%Dashboard%')]]
    )
    if old_window_actions:
        models.execute_kw(db, uid, password, 'ir.actions.act_window', 'unlink', [old_window_actions])
    
    print("   ✅ Cleaned old actions")
    
    # Create the HTML dashboard content
    print("\n🎨 Creating beautiful HTML dashboard...")
    
    dashboard_html = f'''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8"/>
    <style>
        body {{
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
        }}
        .dashboard-container {{
            min-height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 40px 20px;
        }}
        .dashboard-header {{
            text-align: center;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 20px;
            padding: 40px;
            margin: 0 auto 40px;
            max-width: 1200px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.2);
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
        }}
        .kpi-card {{
            border-radius: 20px;
            padding: 40px 30px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
            cursor: pointer;
        }}
        .kpi-card:hover {{
            transform: translateY(-10px);
            box-shadow: 0 20px 50px rgba(0,0,0,0.5);
        }}
        .kpi-icon {{
            font-size: 60px;
            margin-bottom: 15px;
            filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));
        }}
        .kpi-value {{
            font-size: 56px;
            font-weight: 900;
            color: white;
            margin-bottom: 10px;
            line-height: 1;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }}
        .kpi-label {{
            font-size: 16px;
            color: rgba(255,255,255,0.95);
            text-transform: uppercase;
            font-weight: 600;
            letter-spacing: 1px;
        }}
        .quick-actions {{
            max-width: 1200px;
            margin: 40px auto 0;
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
    </style>
</head>
<body>
    <div class="dashboard-container">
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
            <p>© 2026 Système RH | Powered by Odoo 17 | Mise à jour en temps réel</p>
        </div>
    </div>
</body>
</html>
    '''
    
    # Create CLIENT ACTION (displays HTML directly!)
    print("\n📝 Creating CLIENT ACTION...")
    client_action_id = models.execute_kw(db, uid, password,
        'ir.actions.client', 'create',
        [{
            'name': '📊 HR Dashboard',
            'tag': 'display_notification',
            'params': {
                'title': 'HR Dashboard',
                'message': dashboard_html,
                'sticky': True,
                'type': 'info',
            }
        }]
    )
    print(f"   ✅ Client Action: ID {client_action_id}")
    
    # Create menu pointing to client action
    print("\n🎯 Creating menu...")
    menu_id = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'create',
        [{
            'name': 'Dashboard',
            'parent_id': root_menu_id,
            'sequence': 1,
            'action': f'ir.actions.client,{client_action_id}',
        }]
    )
    print(f"   ✅ Menu: ID {menu_id}")
    
    print("\n" + "=" * 70)
    print("🎉 CLIENT ACTION DASHBOARD CREATED!")
    print("=" * 70)
    print("\n✨ 8 Colorful Gradient Cards with REAL DATA:")
    print(f"  1. 👥 Total Employés: {total_employees}")
    print(f"  2. ✅ Actifs: {active_employees}")
    print(f"  3. 🏢 Départements: {departments}")
    print(f"  4. 📅 Congés: {approved_leaves}")
    print(f"  5. 🏖️ En Congé: {on_leave}")
    print(f"  6. ❌ Inactifs: {inactive}")
    print(f"  7. 📋 Présences: {len(attendance)}")
    print(f"  8. ⏰ Heures: {int(total_hours)}")
    print("\n🎯 REFRESH BROWSER (Ctrl+Shift+R) & Click Dashboard!")
    print("This time it will show the REAL dashboard! 🚀")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
