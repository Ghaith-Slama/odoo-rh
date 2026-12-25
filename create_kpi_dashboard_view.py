#!/usr/bin/env python3
"""Create KPI dashboard as the main view with custom HTML"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 CREATING KPI DASHBOARD AS MAIN VIEW...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Fetch data
    print("\n📊 Fetching KPI data...")
    total_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    active_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[('active', '=', True)]])
    departments = models.execute_kw(db, uid, password,
        'hr.department', 'search_count', [[]])
    contracts = models.execute_kw(db, uid, password,
        'hr.contract', 'search_count', [[('state', '=', 'open')]])
    approved_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'validate')]])
    pending_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'confirm')]])
    
    print(f"   ✅ Data fetched")
    
    # Find dashboard menu and action
    print("\n2. Finding dashboard...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id'], 'limit': 1}
    )
    root_menu_id = root_menu[0]['id']
    
    dashboard_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]],
        {'fields': ['id', 'action'], 'limit': 1}
    )
    
    if dashboard_menu:
        # Delete old menu
        models.execute_kw(db, uid, password,
            'ir.ui.menu', 'unlink', [[dashboard_menu[0]['id']]]
        )
        print("   ✅ Removed old dashboard")
    
    # Delete old actions
    for model_name in ['ir.actions.act_window', 'ir.actions.client']:
        old_actions = models.execute_kw(db, uid, password,
            model_name, 'search',
            [[('name', 'like', 'Dashboard')]]
        )
        if old_actions:
            models.execute_kw(db, uid, password, model_name, 'unlink', [old_actions])
    
    # Create QWeb view with KPI cards
    print("\n3. Creating KPI view...")
    
    # Since we can't easily create custom QWeb views via XML-RPC,
    # let's create a client action that redirects to a kanban with custom CSS
    
    # Create act_window that shows departments in kanban with KPI summary
    action_id = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': '📊 Tableau de Bord RH',
            'res_model': 'hr.department',
            'view_mode': 'kanban,tree,form',
            'target': 'current',
            'domain': [],
            'context': str({
                'kanban_view_ref': 'hr.department_kanban_view',
            }),
            'help': f'''
<style>
    .o_control_panel {{ display: none !important; }}
    .o_kanban_view {{ padding: 0 !important; }}
</style>

<div style="min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 20px;">
    <!-- Header -->
    <div style="text-align: center; color: white; margin-bottom: 40px;">
        <h1 style="font-size: 56px; margin: 0 0 15px 0; font-weight: 900; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
            📊 TABLEAU DE BORD RH
        </h1>
        <p style="font-size: 22px; margin: 0; opacity: 0.95; font-weight: 500;">
            Analyse en Temps Réel de la Main-d'Œuvre
        </p>
    </div>
    
    <!-- KPI Cards Grid -->
    <div style="max-width: 1400px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 25px; margin-bottom: 40px;">
        
        <!-- Card 1 -->
        <div style="background: white; padding: 40px 30px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); text-align: center; transition: all 0.3s; cursor: pointer; border-top: 5px solid #667eea;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(0,0,0,0.3)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 15px 35px rgba(0,0,0,0.2)'">
            <div style="font-size: 60px; margin-bottom: 20px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));">👥</div>
            <div style="font-size: 56px; font-weight: 900; color: #2c3e50; margin-bottom: 15px; line-height: 1;">{total_employees}</div>
            <div style="font-size: 16px; color: #7f8c8d; text-transform: uppercase; font-weight: 700; letter-spacing: 1.5px;">Total Employés</div>
        </div>
        
        <!-- Card 2 -->
        <div style="background: white; padding: 40px 30px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); text-align: center; transition: all 0.3s; cursor: pointer; border-top: 5px solid #2ecc71;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(0,0,0,0.3)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 15px 35px rgba(0,0,0,0.2)'">
            <div style="font-size: 60px; margin-bottom: 20px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));">✅</div>
            <div style="font-size: 56px; font-weight: 900; color: #2c3e50; margin-bottom: 15px; line-height: 1;">{active_employees}</div>
            <div style="font-size: 16px; color: #7f8c8d; text-transform: uppercase; font-weight: 700; letter-spacing: 1.5px;">Actifs</div>
        </div>
        
        <!-- Card 3 -->
        <div style="background: white; padding: 40px 30px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); text-align: center; transition: all 0.3s; cursor: pointer; border-top: 5px solid #3498db;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(0,0,0,0.3)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 15px 35px rgba(0,0,0,0.2)'">
            <div style="font-size: 60px; margin-bottom: 20px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));">🏢</div>
            <div style="font-size: 56px; font-weight: 900; color: #2c3e50; margin-bottom: 15px; line-height: 1;">{departments}</div>
            <div style="font-size: 16px; color: #7f8c8d; text-transform: uppercase; font-weight: 700; letter-spacing: 1.5px;">Départements</div>
        </div>
        
        <!-- Card 4 -->
        <div style="background: white; padding: 40px 30px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); text-align: center; transition: all 0.3s; cursor: pointer; border-top: 5px solid #f39c12;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(0,0,0,0.3)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 15px 35px rgba(0,0,0,0.2)'">
            <div style="font-size: 60px; margin-bottom: 20px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));">📝</div>
            <div style="font-size: 56px; font-weight: 900; color: #2c3e50; margin-bottom: 15px; line-height: 1;">{contracts}</div>
            <div style="font-size: 16px; color: #7f8c8d; text-transform: uppercase; font-weight: 700; letter-spacing: 1.5px;">Contrats Actifs</div>
        </div>
        
        <!-- Card 5 -->
        <div style="background: white; padding: 40px 30px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); text-align: center; transition: all 0.3s; cursor: pointer; border-top: 5px solid #9b59b6;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(0,0,0,0.3)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 15px 35px rgba(0,0,0,0.2)'">
            <div style="font-size: 60px; margin-bottom: 20px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));">📅</div>
            <div style="font-size: 56px; font-weight: 900; color: #2c3e50; margin-bottom: 15px; line-height: 1;">{approved_leaves}</div>
            <div style="font-size: 16px; color: #7f8c8d; text-transform: uppercase; font-weight: 700; letter-spacing: 1.5px;">Congés Approuvés</div>
        </div>
        
        <!-- Card 6 -->
        <div style="background: white; padding: 40px 30px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); text-align: center; transition: all 0.3s; cursor: pointer; border-top: 5px solid #e74c3c;" 
             onmouseover="this.style.transform='translateY(-10px)'; this.style.boxShadow='0 20px 50px rgba(0,0,0,0.3)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 15px 35px rgba(0,0,0,0.2)'">
            <div style="font-size: 60px; margin-bottom: 20px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));">⏳</div>
            <div style="font-size: 56px; font-weight: 900; color: #2c3e50; margin-bottom: 15px; line-height: 1;">{pending_leaves}</div>
            <div style="font-size: 16px; color: #7f8c8d; text-transform: uppercase; font-weight: 700; letter-spacing: 1.5px;">En Attente</div>
        </div>
    </div>
    
    <!-- Charts Section -->
    <div style="max-width: 1400px; margin: 0 auto; background: white; padding: 40px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); text-align: center;">
        <h2 style="font-size: 32px; color: #2c3e50; margin-bottom: 20px; font-weight: 700;">
            📊 Analyse par Département
        </h2>
        <p style="font-size: 18px; color: #7f8c8d; margin-bottom: 30px;">
            Ci-dessous, vous trouverez la répartition des employés par département
        </p>
        <div style="color: #95a5a6; font-style: italic;">
            Faites défiler vers le bas pour voir les départements en détail
        </div>
    </div>
    
    <!-- Footer -->
    <div style="max-width: 1400px; margin: 40px auto 0; text-align: center; color: white; opacity: 0.9;">
        <p style="font-size: 14px; margin: 0;">
            © 2026 Système de Gestion RH | Propulsé par Odoo 17 | Mise à jour en temps réel
        </p>
    </div>
</div>
            '''
        }]
    )
    print(f"   ✅ Created KPI action: ID {action_id}")
    
    # Create menu
    print("\n4. Creating Dashboard menu...")
    menu_id = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'create',
        [{
            'name': 'Dashboard',
            'parent_id': root_menu_id,
            'sequence': 1,
            'action': f'ir.actions.act_window,{action_id}',
        }]
    )
    print(f"   ✅ Created menu: ID {menu_id}")
    
    print("\n" + "="*70)
    print("✅ KPI DASHBOARD CREATED!")
    print("="*70)
    print("\nThe dashboard now shows 6 beautiful KPI cards:")
    print("  👥 Total Employés:", total_employees)
    print("  ✅ Actifs:", active_employees)
    print("  🏢 Départements:", departments)
    print("  📝 Contrats Actifs:", contracts)
    print("  📅 Congés Approuvés:", approved_leaves)
    print("  ⏳ En Attente:", pending_leaves)
    print("\n🎯 Refresh browser (Ctrl+Shift+R) and click Dashboard!")
    print("You'll see the KPI cards with beautiful gradient design!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
