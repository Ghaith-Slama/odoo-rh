#!/usr/bin/env python3
"""Create SIMPLE BEAUTIFUL Dashboard - Like the reference image"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 CREATING SIMPLE BEAUTIFUL DASHBOARD...")
print("=" * 70)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print("✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Fetch simple KPI data
    print("\n📊 Fetching data...")
    total_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    active_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[('active', '=', True)]])
    departments = models.execute_kw(db, uid, password,
        'hr.department', 'search_count', [[]])
    approved_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'validate')]])
    pending_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'confirm')]])
    contracts = models.execute_kw(db, uid, password,
        'hr.contract', 'search_count', [[('state', '=', 'open')]])
    
    # On leave today
    from datetime import datetime
    today = datetime.now().strftime('%Y-%m-%d')
    on_leave = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count',
        [[('state', '=', 'validate'),
          ('date_from', '<=', today),
          ('date_to', '>=', today)]])
    
    # Attendance
    from datetime import timedelta
    date_30d = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    attendance = models.execute_kw(db, uid, password,
        'hr.attendance', 'search_read',
        [[('check_in', '>=', date_30d)]],
        {'fields': ['worked_hours']})
    total_hours = sum([r.get('worked_hours', 0) for r in attendance])
    
    inactive = total_employees - active_employees
    
    print(f"   ✅ {total_employees} employees, {departments} departments")
    
    # Find and clean
    print("\n🔧 Setting up...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id'], 'limit': 1}
    )
    root_menu_id = root_menu[0]['id']
    
    # Delete old
    old_menus = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]]
    )
    if old_menus:
        models.execute_kw(db, uid, password, 'ir.ui.menu', 'unlink', [old_menus])
    
    for action_model in ['ir.actions.act_window']:
        old_actions = models.execute_kw(db, uid, password,
            action_model, 'search',
            [[('name', 'like', '%Tableau%')]])
        if old_actions:
            models.execute_kw(db, uid, password, action_model, 'unlink', [old_actions])
    
    print("   ✅ Cleaned")
    
    # Create SIMPLE beautiful HTML
    print("\n🎨 Creating beautiful dashboard...")
    
    simple_dashboard = f'''
<div style="min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 20px;">
    <!-- Header -->
    <div style="text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; padding: 40px; margin: 0 auto 40px; max-width: 1200px; box-shadow: 0 15px 35px rgba(0,0,0,0.2);">
        <h1 style="color: white; font-size: 48px; font-weight: 900; margin: 0 0 15px 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
            📊 HR DASHBOARD
        </h1>
        <p style="color: white; font-size: 20px; margin: 0; opacity: 0.95; font-weight: 500;">
            Tableau de Bord RH - Analyse en Temps Réel
        </p>
    </div>
    
    <!-- KPI Cards Grid -->
    <div style="max-width: 1200px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px;">
        
        <!-- Card 1: Total Employees -->
        <div style="background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(102,126,234,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(102,126,234,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(102,126,234,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">👥</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{total_employees}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">TOTAL EMPLOYÉS</div>
        </div>
        
        <!-- Card 2: Active -->
        <div style="background: linear-gradient(135deg, #2ecc71, #27ae60); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(46,204,113,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(46,204,113,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(46,204,113,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">✅</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{active_employees}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">ACTIFS</div>
        </div>
        
        <!-- Card 3: Departments -->
        <div style="background: linear-gradient(135deg, #3498db, #2980b9); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(52,152,219,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(52,152,219,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(52,152,219,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">🏢</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{departments}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">DÉPARTEMENTS</div>
        </div>
        
        <!-- Card 4: Leaves -->
        <div style="background: linear-gradient(135deg, #f39c12, #e67e22); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(243,156,18,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(243,156,18,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(243,156,18,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">📅</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{approved_leaves}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">CONGÉS</div>
        </div>
        
        <!-- Card 5: On Leave -->
        <div style="background: linear-gradient(135deg, #ffc107, #ff9800); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(255,193,7,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(255,193,7,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(255,193,7,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">🏖️</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{on_leave}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">EN CONGÉ</div>
        </div>
        
        <!-- Card 6: Inactive -->
        <div style="background: linear-gradient(135deg, #e74c3c, #c0392b); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(231,76,60,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(231,76,60,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(231,76,60,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">❌</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{inactive}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">INACTIFS</div>
        </div>
        
        <!-- Card 7: Attendance -->
        <div style="background: linear-gradient(135deg, #9b59b6, #8e44ad); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(155,89,182,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(155,89,182,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(155,89,182,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">📋</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{len(attendance)}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">PRÉSENCES</div>
        </div>
        
        <!-- Card 8: Hours -->
        <div style="background: linear-gradient(135deg, #1abc9c, #16a085); border-radius: 20px; padding: 40px 30px; text-align: center; box-shadow: 0 10px 30px rgba(26,188,156,0.3); transition: all 0.3s;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(26,188,156,0.5)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(26,188,156,0.3)'">
            <div style="font-size: 60px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">⏰</div>
            <div style="font-size: 56px; font-weight: 900; color: white; margin-bottom: 10px; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{int(total_hours)}</div>
            <div style="font-size: 16px; color: rgba(255,255,255,0.95); text-transform: uppercase; font-weight: 600; letter-spacing: 1px;">HEURES</div>
        </div>
    </div>
    
    <!-- Quick Actions -->
    <div style="max-width: 1200px; margin: 40px auto 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">
        <a href="/web#action=&model=hr.employee&view_type=kanban" style="text-decoration: none; background: white; padding: 20px; border-radius: 15px; text-align: center; box-shadow: 0 5px 20px rgba(0,0,0,0.15); transition: all 0.3s;" onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
            <div style="font-size: 24px; margin-bottom: 8px;">👥</div>
            <div style="color: #2c3e50; font-weight: 700; font-size: 15px;">Voir Employés</div>
        </a>
        <a href="/web#action=&model=hr.department&view_type=tree" style="text-decoration: none; background: white; padding: 20px; border-radius: 15px; text-align: center; box-shadow: 0 5px 20px rgba(0,0,0,0.15); transition: all 0.3s;" onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
            <div style="font-size: 24px; margin-bottom: 8px;">🏢</div>
            <div style="color: #2c3e50; font-weight: 700; font-size: 15px;">Départements</div>
        </a>
        <a href="/web#action=&model=hr.leave&view_type=tree" style="text-decoration: none; background: white; padding: 20px; border-radius: 15px; text-align: center; box-shadow: 0 5px 20px rgba(0,0,0,0.15); transition: all 0.3s;" onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
            <div style="font-size: 24px; margin-bottom: 8px;">📅</div>
            <div style="color: #2c3e50; font-weight: 700; font-size: 15px;">Congés</div>
        </a>
        <a href="/web#action=&model=hr.attendance&view_type=tree" style="text-decoration: none; background: white; padding: 20px; border-radius: 15px; text-align: center; box-shadow: 0 5px 20px rgba(0,0,0,0.15); transition: all 0.3s;" onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
            <div style="font-size: 24px; margin-bottom: 8px;">⏰</div>
            <div style="color: #2c3e50; font-weight: 700; font-size: 15px;">Présences</div>
        </a>
    </div>
    
    <!-- Footer -->
    <div style="text-align: center; color: white; opacity: 0.9; margin-top: 40px; font-size: 14px;">
        <p style="margin: 0;">© 2026 Système RH | Powered by Odoo 17 | Mise à jour en temps réel</p>
    </div>
</div>
    '''
    
    # Create action
    print("\n📝 Creating action...")
    action_id = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': '📊 Dashboard RH',
            'res_model': 'hr.employee',
            'view_mode': 'kanban',
            'target': 'current',
            'help': simple_dashboard,
        }]
    )
    print(f"   ✅ Action: ID {action_id}")
    
    # Create menu
    print("\n🎯 Creating menu...")
    menu_id = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'create',
        [{
            'name': 'Dashboard',
            'parent_id': root_menu_id,
            'sequence': 1,
            'action': f'ir.actions.act_window,{action_id}',
        }]
    )
    print(f"   ✅ Menu: ID {menu_id}")
    
    print("\n" + "=" * 70)
    print("🎉 SIMPLE BEAUTIFUL DASHBOARD CREATED!")
    print("=" * 70)
    print("\n✨ 8 Colorful Gradient Cards:")
    print(f"  1. 👥 Total Employés: {total_employees} (purple)")
    print(f"  2. ✅ Actifs: {active_employees} (green)")
    print(f"  3. 🏢 Départements: {departments} (blue)")
    print(f"  4. 📅 Congés: {approved_leaves} (orange)")
    print(f"  5. 🏖️ En Congé: {on_leave} (yellow)")
    print(f"  6. ❌ Inactifs: {inactive} (red)")
    print(f"  7. 📋 Présences: {len(attendance)} (purple)")
    print(f"  8. ⏰ Heures: {int(total_hours)} (teal)")
    print("\n🎯 REFRESH BROWSER (Ctrl+Shift+R) & Click Dashboard!")
    print("Simple, beautiful, perfect! 🚀")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
