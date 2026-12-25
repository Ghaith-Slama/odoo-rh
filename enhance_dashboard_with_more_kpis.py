#!/usr/bin/env python3
"""Enhance dashboard with MORE KPIs - Complete HR Analytics"""
import xmlrpc.client
from datetime import datetime, timedelta

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 ENHANCING DASHBOARD WITH MORE KPIs...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Fetch ALL KPI data
    print("\n📊 Fetching comprehensive KPI data...")
    
    # Employee Statistics
    total_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    
    active_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[('active', '=', True)]])
    
    # Departments
    departments = models.execute_kw(db, uid, password,
        'hr.department', 'search_count', [[]])
    
    # Job Positions
    job_positions = models.execute_kw(db, uid, password,
        'hr.job', 'search_count', [[]])
    
    # Contracts
    total_contracts = models.execute_kw(db, uid, password,
        'hr.contract', 'search_count', [[]])
    
    active_contracts = models.execute_kw(db, uid, password,
        'hr.contract', 'search_count', [[('state', '=', 'open')]])
    
    # Leaves
    approved_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'validate')]])
    
    pending_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'confirm')]])
    
    refused_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'refuse')]])
    
    # Employees on leave TODAY
    today = datetime.now().strftime('%Y-%m-%d')
    employees_on_leave = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [
            [('state', '=', 'validate'),
             ('date_from', '<=', today),
             ('date_to', '>=', today)]
        ])
    
    # Attendance (last 30 days)
    date_30_days_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    attendance_records = models.execute_kw(db, uid, password,
        'hr.attendance', 'search_read',
        [[('check_in', '>=', date_30_days_ago)]],
        {'fields': ['worked_hours']}
    )
    
    attendance_count = len(attendance_records)
    total_hours = sum([r.get('worked_hours', 0) for r in attendance_records])
    
    # Calculate rates
    contract_rate = int((active_contracts / max(total_employees, 1)) * 100)
    leave_approval_rate = int((approved_leaves / max(approved_leaves + refused_leaves, 1)) * 100)
    attendance_rate = int((active_employees - employees_on_leave) / max(active_employees, 1) * 100)
    
    print(f"   ✅ Total Employees: {total_employees}")
    print(f"   ✅ Active Employees: {active_employees}")
    print(f"   ✅ Departments: {departments}")
    print(f"   ✅ Contracts: {active_contracts}/{total_contracts}")
    print(f"   ✅ Leaves: {approved_leaves} approved, {pending_leaves} pending")
    print(f"   ✅ On Leave Today: {employees_on_leave}")
    print(f"   ✅ Attendance (30d): {attendance_count} records, {total_hours:.1f} hours")
    
    # Find HR Management menu
    print("\n2. Updating dashboard...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id'], 'limit': 1}
    )
    
    root_menu_id = root_menu[0]['id']
    
    # Find Dashboard menu
    dashboard_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]],
        {'fields': ['id', 'action'], 'limit': 1}
    )
    
    if not dashboard_menu:
        print("   ❌ Dashboard menu not found!")
        exit(1)
    
    # Get action ID
    action_ref = dashboard_menu[0].get('action', '')
    if ',' in action_ref:
        action_id = int(action_ref.split(',')[1])
    else:
        print("   ❌ Invalid action reference!")
        exit(1)
    
    print(f"   ✅ Found dashboard action ID: {action_id}")
    
    # Update action with enhanced KPIs
    print("\n3. Adding MORE KPIs to dashboard...")
    
    enhanced_help = f'''
        <div style="padding: 40px; text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; color: white; margin: 20px;">
            <h1 style="font-size: 56px; margin-bottom: 20px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); font-weight: 900;">
                📊 TABLEAU DE BORD RH
            </h1>
            <p style="font-size: 22px; opacity: 0.95; font-weight: 500;">Analyse en temps réel de la main-d'œuvre</p>
        </div>
        
        <!-- ROW 1: Main KPIs -->
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; margin: 30px 20px;">
            
            <div style="background: linear-gradient(135deg, #667eea, #764ba2); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(102,126,234,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">👥</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{total_employees}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Nombre Total d'Employés</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #2ecc71, #27ae60); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(46,204,113,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">✅</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{active_employees}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Employés Actifs</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #3498db, #2980b9); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(52,152,219,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">🏢</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{departments}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Départements</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #f39c12, #e67e22); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(243,156,18,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">💼</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{job_positions}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Postes</div>
            </div>
        </div>
        
        <!-- ROW 2: Contract KPIs -->
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; margin: 20px;">
            
            <div style="background: linear-gradient(135deg, #9b59b6, #8e44ad); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(155,89,182,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">📝</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{active_contracts}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Contrats Actifs</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #1abc9c, #16a085); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(26,188,156,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">📈</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{contract_rate}%</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Taux de Contrats</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #e74c3c, #c0392b); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(231,76,60,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">🏖️</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{employees_on_leave}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">En Congé Aujourd'hui</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #f1c40f, #f39c12); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(241,196,15,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">✔️</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{attendance_rate}%</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Taux de Présence</div>
            </div>
        </div>
        
        <!-- ROW 3: Leave KPIs -->
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; margin: 20px;">
            
            <div style="background: linear-gradient(135deg, #16a085, #1abc9c); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(22,160,133,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">📅</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{approved_leaves}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Congés Approuvés</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #e67e22, #d35400); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(230,126,34,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">⏳</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{pending_leaves}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Congés en Attente</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #34495e, #2c3e50); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(52,73,94,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">⏰</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{int(total_hours)}</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Heures Travaillées (30j)</div>
            </div>
            
            <div style="background: linear-gradient(135deg, #c0392b, #e74c3c); padding: 35px 25px; border-radius: 18px; color: white; box-shadow: 0 15px 35px rgba(192,57,43,0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-10px)'" onmouseout="this.style.transform='translateY(0)'">
                <div style="font-size: 56px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">📊</div>
                <div style="font-size: 52px; font-weight: 900; line-height: 1; margin-bottom: 12px;">{leave_approval_rate}%</div>
                <div style="font-size: 15px; text-transform: uppercase; opacity: 0.95; font-weight: 600; letter-spacing: 1px;">Taux d'Approbation</div>
            </div>
        </div>
        
        <!-- Footer Section -->
        <div style="text-align: center; margin: 40px 20px; padding: 40px; background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); border-radius: 18px; box-shadow: 0 5px 20px rgba(0,0,0,0.08);">
            <h2 style="color: #2c3e50; margin-bottom: 20px; font-size: 32px; font-weight: 700;">📊 Analyse par Département</h2>
            <p style="color: #7f8c8d; font-size: 18px; margin-bottom: 25px;">Cliquez sur le bouton "Graph" ci-dessus pour visualiser les graphiques détaillés</p>
            <div style="display: inline-flex; gap: 15px;">
                <span style="background: #667eea; color: white; padding: 12px 24px; border-radius: 10px; font-weight: 600;">📈 Graphiques Interactifs</span>
                <span style="background: #2ecc71; color: white; padding: 12px 24px; border-radius: 10px; font-weight: 600;">📊 Tableaux Croisés</span>
                <span style="background: #3498db; color: white; padding: 12px 24px; border-radius: 10px; font-weight: 600;">📋 Listes Détaillées</span>
            </div>
        </div>
        
        <div style="text-align: center; padding: 25px; color: #95a5a6; font-size: 14px;">
            <p style="margin: 0;">© 2026 Système de Gestion RH | Propulsé par Odoo 17 | Tableau de Bord en Temps Réel</p>
        </div>
    '''
    
    models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'write',
        [[action_id], {'help': enhanced_help}]
    )
    
    print("   ✅ Dashboard updated with 12 KPIs!")
    
    print("\n" + "="*70)
    print("✅ DASHBOARD ENHANCED WITH MORE KPIs!")
    print("="*70)
    print("\n📊 KPIs Added:")
    print("  1. 👥 Nombre Total d'Employés:", total_employees)
    print("  2. ✅ Employés Actifs:", active_employees)
    print("  3. 🏢 Départements:", departments)
    print("  4. 💼 Postes:", job_positions)
    print("  5. 📝 Contrats Actifs:", active_contracts)
    print("  6. 📈 Taux de Contrats:", f"{contract_rate}%")
    print("  7. 🏖️ En Congé Aujourd'hui:", employees_on_leave)
    print("  8. ✔️ Taux de Présence:", f"{attendance_rate}%")
    print("  9. 📅 Congés Approuvés:", approved_leaves)
    print(" 10. ⏳ Congés en Attente:", pending_leaves)
    print(" 11. ⏰ Heures Travaillées (30j):", int(total_hours))
    print(" 12. 📊 Taux d'Approbation:", f"{leave_approval_rate}%")
    
    print("\n🎯 NOW: Refresh your browser (Ctrl+Shift+R)")
    print("Click Dashboard to see ALL 12 KPIs in beautiful design!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
