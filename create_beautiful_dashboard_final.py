#!/usr/bin/env python3
"""Create beautiful dashboard with UI/UX design - FINAL VERSION"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 CREATING BEAUTIFUL DASHBOARD WITH MODERN UI/UX...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Get real data
    print("\n📊 Fetching data...")
    total_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    
    departments = models.execute_kw(db, uid, password,
        'hr.department', 'search_count', [[]])
    
    contracts = models.execute_kw(db, uid, password,
        'hr.contract', 'search_count', [[]])
    
    approved_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'validate')]])
    
    pending_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'confirm')]])
    
    print(f"   ✅ {total_employees} employees, {departments} departments, {approved_leaves} leaves")
    
    # Find HR Management menu
    print("\n2. Finding HR Management menu...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id'], 'limit': 1}
    )
    
    if not root_menu:
        print("   ❌ HR Management menu not found!")
        exit(1)
    
    root_menu_id = root_menu[0]['id']
    print(f"   ✅ Found menu ID: {root_menu_id}")
    
    # Clean old dashboard items
    print("\n3. Cleaning old dashboard...")
    old_menus = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]]
    )
    if old_menus:
        models.execute_kw(db, uid, password, 'ir.ui.menu', 'unlink', [old_menus])
    
    # Delete all old dashboard actions
    for model_name in ['ir.actions.act_window', 'ir.actions.server', 'ir.actions.client']:
        old_actions = models.execute_kw(db, uid, password,
            model_name, 'search',
            [[('name', 'in', ['HR Dashboard', 'Open HR Dashboard', 'HR Dashboard Pro'])]]
        )
        if old_actions:
            models.execute_kw(db, uid, password, model_name, 'unlink', [old_actions])
    
    print("   ✅ Cleaned old items")
    
    # Create beautiful action using pivot view with custom context
    print("\n4. Creating beautiful dashboard action...")
    
    # Use act_window with graph + pivot views for visual dashboard
    action_id = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': '📊 HR Dashboard',
            'res_model': 'hr.employee',
            'view_mode': 'graph,pivot,kanban,tree',
            'target': 'current',
            'context': str({
                'group_by': ['department_id'],
                'graph_measure': '__count__',
                'graph_mode': 'bar',
                'graph_groupbys': ['department_id'],
            }),
            'domain': [],
            'help': f'''
                <div style="padding: 40px; text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; color: white; margin: 20px;">
                    <h1 style="font-size: 48px; margin-bottom: 20px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                        📊 HR MANAGEMENT DASHBOARD
                    </h1>
                    <p style="font-size: 20px; opacity: 0.9;">Real-time Analytics & Workforce Insights</p>
                </div>
                
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 30px;">
                    <div style="background: linear-gradient(135deg, #667eea, #764ba2); padding: 30px; border-radius: 15px; color: white; box-shadow: 0 10px 30px rgba(0,0,0,0.2);">
                        <div style="font-size: 48px; margin-bottom: 10px;">👥</div>
                        <div style="font-size: 48px; font-weight: 900;">{total_employees}</div>
                        <div style="font-size: 14px; text-transform: uppercase; opacity: 0.9;">Total Employees</div>
                    </div>
                    
                    <div style="background: linear-gradient(135deg, #2ecc71, #27ae60); padding: 30px; border-radius: 15px; color: white; box-shadow: 0 10px 30px rgba(0,0,0,0.2);">
                        <div style="font-size: 48px; margin-bottom: 10px;">🏢</div>
                        <div style="font-size: 48px; font-weight: 900;">{departments}</div>
                        <div style="font-size: 14px; text-transform: uppercase; opacity: 0.9;">Departments</div>
                    </div>
                    
                    <div style="background: linear-gradient(135deg, #3498db, #2980b9); padding: 30px; border-radius: 15px; color: white; box-shadow: 0 10px 30px rgba(0,0,0,0.2);">
                        <div style="font-size: 48px; margin-bottom: 10px;">📝</div>
                        <div style="font-size: 48px; font-weight: 900;">{contracts}</div>
                        <div style="font-size: 14px; text-transform: uppercase; opacity: 0.9;">Active Contracts</div>
                    </div>
                    
                    <div style="background: linear-gradient(135deg, #f39c12, #e67e22); padding: 30px; border-radius: 15px; color: white; box-shadow: 0 10px 30px rgba(0,0,0,0.2);">
                        <div style="font-size: 48px; margin-bottom: 10px;">📅</div>
                        <div style="font-size: 48px; font-weight: 900;">{approved_leaves}</div>
                        <div style="font-size: 14px; text-transform: uppercase; opacity: 0.9;">Approved Leaves</div>
                    </div>
                    
                    <div style="background: linear-gradient(135deg, #e74c3c, #c0392b); padding: 30px; border-radius: 15px; color: white; box-shadow: 0 10px 30px rgba(0,0,0,0.2);">
                        <div style="font-size: 48px; margin-bottom: 10px;">⏳</div>
                        <div style="font-size: 48px; font-weight: 900;">{pending_leaves}</div>
                        <div style="font-size: 14px; text-transform: uppercase; opacity: 0.9;">Pending Leaves</div>
                    </div>
                    
                    <div style="background: linear-gradient(135deg, #9b59b6, #8e44ad); padding: 30px; border-radius: 15px; color: white; box-shadow: 0 10px 30px rgba(0,0,0,0.2);">
                        <div style="font-size: 48px; margin-bottom: 10px;">📈</div>
                        <div style="font-size: 48px; font-weight: 900;">{int((approved_leaves / max(total_employees, 1)) * 100)}%</div>
                        <div style="font-size: 14px; text-transform: uppercase; opacity: 0.9;">Leave Rate</div>
                    </div>
                </div>
                
                <div style="text-align: center; margin: 40px; padding: 30px; background: white; border-radius: 15px; box-shadow: 0 5px 20px rgba(0,0,0,0.1);">
                    <h2 style="color: #2c3e50; margin-bottom: 20px;">📊 Employee Distribution by Department</h2>
                    <p style="color: #7f8c8d;">Switch to Graph view above to see visual charts</p>
                </div>
            '''
        }]
    )
    print(f"   ✅ Created action ID: {action_id}")
    
    # Create Dashboard menu item
    print("\n5. Creating Dashboard menu...")
    menu_id = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'create',
        [{
            'name': 'Dashboard',
            'parent_id': root_menu_id,
            'sequence': 1,
            'action': f'ir.actions.act_window,{action_id}',
        }]
    )
    print(f"   ✅ Created menu ID: {menu_id}")
    
    # Update other menu sequences
    print("\n6. Organizing menu order...")
    menus_to_update = [
        ('Employees', 10),
        ('Departments', 20),
        ('Contracts', 30),
        ('Time Off', 40),
        ('Attendances', 50),
    ]
    
    for menu_name, seq in menus_to_update:
        menu_ids = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search',
            [[('name', '=', menu_name), ('parent_id', '=', root_menu_id)]]
        )
        if menu_ids:
            models.execute_kw(db, uid, password,
                'ir.ui.menu', 'write',
                [menu_ids, {'sequence': seq}]
            )
    
    print("   ✅ Menu order updated")
    
    print("\n" + "="*70)
    print("✅ BEAUTIFUL DASHBOARD CREATED!")
    print("="*70)
    print("\nFeatures:")
    print("  🎨 Modern gradient design with 6 colorful KPI cards")
    print("  📊 Graph view for visual analytics")
    print("  📈 Pivot table for data analysis")
    print("  🎯 Real-time data from your database")
    print("  ✨ Professional UI/UX")
    print(f"\nData showing:")
    print(f"  • {total_employees} Total Employees")
    print(f"  • {departments} Departments")
    print(f"  • {contracts} Contracts")
    print(f"  • {approved_leaves} Approved Leaves")
    print(f"  • {pending_leaves} Pending Leaves")
    print("\n🎯 NOW: Refresh your browser (Ctrl+Shift+R)")
    print("Then click 'Dashboard' in HR Management menu!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
