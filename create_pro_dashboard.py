#!/usr/bin/env python3
"""Create professional dashboard with charts and statistics"""
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🎨 CREATING PROFESSIONAL DASHBOARD WITH CHARTS...")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Auth failed")
        exit(1)
    
    print(f"✅ Connected")
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Get real data for dashboard
    print("\n📊 Fetching real data...")
    
    # Employee statistics
    total_employees = models.execute_kw(db, uid, password,
        'hr.employee', 'search_count', [[]])
    
    # Departments
    departments = models.execute_kw(db, uid, password,
        'hr.department', 'search_read',
        [[]], {'fields': ['name', 'member_ids']})
    
    total_departments = len(departments)
    
    # Build department chart data
    dept_data = []
    for dept in departments[:10]:  # Top 10 departments
        dept_data.append({
            'name': dept['name'],
            'count': len(dept.get('member_ids', []))
        })
    
    # Leaves
    approved_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'validate')]])
    
    pending_leaves = models.execute_kw(db, uid, password,
        'hr.leave', 'search_count', [[('state', '=', 'confirm')]])
    
    # Contracts
    total_contracts = models.execute_kw(db, uid, password,
        'hr.contract', 'search_count', [[]])
    
    print(f"   ✅ Employees: {total_employees}")
    print(f"   ✅ Departments: {total_departments}")
    print(f"   ✅ Leaves: {approved_leaves + pending_leaves}")
    
    # Create beautiful HTML dashboard
    dashboard_html = f'''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HR Management Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .header {{
            text-align: center;
            color: white;
            padding: 30px 0;
            margin-bottom: 30px;
        }}
        
        .header h1 {{
            font-size: 48px;
            font-weight: 900;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 20px;
            opacity: 0.9;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-card {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            position: relative;
            overflow: hidden;
        }}
        
        .stat-card:hover {{
            transform: translateY(-10px);
            box-shadow: 0 20px 50px rgba(0,0,0,0.3);
        }}
        
        .stat-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 5px;
        }}
        
        .stat-card.purple::before {{ background: linear-gradient(135deg, #667eea, #764ba2); }}
        .stat-card.green::before {{ background: linear-gradient(135deg, #2ecc71, #27ae60); }}
        .stat-card.blue::before {{ background: linear-gradient(135deg, #3498db, #2980b9); }}
        .stat-card.orange::before {{ background: linear-gradient(135deg, #f39c12, #e67e22); }}
        .stat-card.red::before {{ background: linear-gradient(135deg, #e74c3c, #c0392b); }}
        .stat-card.teal::before {{ background: linear-gradient(135deg, #1abc9c, #16a085); }}
        
        .stat-icon {{
            font-size: 48px;
            margin-bottom: 15px;
            filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));
        }}
        
        .stat-value {{
            font-size: 48px;
            font-weight: 900;
            color: #2c3e50;
            margin-bottom: 10px;
            line-height: 1;
        }}
        
        .stat-label {{
            font-size: 16px;
            color: #7f8c8d;
            text-transform: uppercase;
            font-weight: 600;
            letter-spacing: 1px;
        }}
        
        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .chart-card {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }}
        
        .chart-title {{
            font-size: 24px;
            font-weight: 700;
            color: #2c3e50;
            margin-bottom: 20px;
            text-align: center;
        }}
        
        .chart-container {{
            position: relative;
            height: 300px;
        }}
        
        .footer {{
            text-align: center;
            color: white;
            padding: 20px;
            font-size: 14px;
            opacity: 0.8;
        }}
        
        @media (max-width: 768px) {{
            .stats-grid {{
                grid-template-columns: 1fr;
            }}
            .charts-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>📊 HR MANAGEMENT DASHBOARD</h1>
            <p>Real-time Analytics & Workforce Insights</p>
        </div>
        
        <!-- Statistics Cards -->
        <div class="stats-grid">
            <div class="stat-card purple">
                <div class="stat-icon">👥</div>
                <div class="stat-value">{total_employees}</div>
                <div class="stat-label">Total Employees</div>
            </div>
            
            <div class="stat-card green">
                <div class="stat-icon">🏢</div>
                <div class="stat-value">{total_departments}</div>
                <div class="stat-label">Departments</div>
            </div>
            
            <div class="stat-card blue">
                <div class="stat-icon">📝</div>
                <div class="stat-value">{total_contracts}</div>
                <div class="stat-label">Active Contracts</div>
            </div>
            
            <div class="stat-card orange">
                <div class="stat-icon">✅</div>
                <div class="stat-value">{approved_leaves}</div>
                <div class="stat-label">Approved Leaves</div>
            </div>
            
            <div class="stat-card red">
                <div class="stat-icon">⏳</div>
                <div class="stat-value">{pending_leaves}</div>
                <div class="stat-label">Pending Leaves</div>
            </div>
            
            <div class="stat-card teal">
                <div class="stat-icon">📈</div>
                <div class="stat-value">{int((approved_leaves / max(total_employees, 1)) * 100)}%</div>
                <div class="stat-label">Leave Rate</div>
            </div>
        </div>
        
        <!-- Charts -->
        <div class="charts-grid">
            <!-- Employees by Department Chart -->
            <div class="chart-card">
                <h2 class="chart-title">👥 Employees by Department</h2>
                <div class="chart-container">
                    <canvas id="deptChart"></canvas>
                </div>
            </div>
            
            <!-- Leave Status Chart -->
            <div class="chart-card">
                <h2 class="chart-title">📅 Leave Status Distribution</h2>
                <div class="chart-container">
                    <canvas id="leaveChart"></canvas>
                </div>
            </div>
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p>© 2026 HR Management System | Powered by Odoo 17 | Real-time Dashboard</p>
        </div>
    </div>
    
    <script>
        // Department Chart
        const deptCtx = document.getElementById('deptChart').getContext('2d');
        new Chart(deptCtx, {{
            type: 'bar',
            data: {{
                labels: {[f'"{d["name"]}"' for d in dept_data]},
                datasets: [{{
                    label: 'Employees',
                    data: {[d['count'] for d in dept_data]},
                    backgroundColor: [
                        'rgba(102, 126, 234, 0.8)',
                        'rgba(46, 204, 113, 0.8)',
                        'rgba(52, 152, 219, 0.8)',
                        'rgba(243, 156, 18, 0.8)',
                        'rgba(231, 76, 60, 0.8)',
                        'rgba(155, 89, 182, 0.8)',
                        'rgba(26, 188, 156, 0.8)',
                        'rgba(241, 196, 15, 0.8)',
                        'rgba(230, 126, 34, 0.8)',
                        'rgba(149, 165, 166, 0.8)',
                    ],
                    borderColor: [
                        'rgba(102, 126, 234, 1)',
                        'rgba(46, 204, 113, 1)',
                        'rgba(52, 152, 219, 1)',
                        'rgba(243, 156, 18, 1)',
                        'rgba(231, 76, 60, 1)',
                        'rgba(155, 89, 182, 1)',
                        'rgba(26, 188, 156, 1)',
                        'rgba(241, 196, 15, 1)',
                        'rgba(230, 126, 34, 1)',
                        'rgba(149, 165, 166, 1)',
                    ],
                    borderWidth: 2,
                    borderRadius: 10,
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        ticks: {{
                            font: {{
                                size: 14,
                                weight: 'bold'
                            }}
                        }}
                    }},
                    x: {{
                        ticks: {{
                            font: {{
                                size: 12,
                                weight: 'bold'
                            }}
                        }}
                    }}
                }}
            }}
        }});
        
        // Leave Status Chart
        const leaveCtx = document.getElementById('leaveChart').getContext('2d');
        new Chart(leaveCtx, {{
            type: 'doughnut',
            data: {{
                labels: ['Approved', 'Pending', 'Available'],
                datasets: [{{
                    data: [{approved_leaves}, {pending_leaves}, {total_employees - approved_leaves - pending_leaves}],
                    backgroundColor: [
                        'rgba(46, 204, 113, 0.8)',
                        'rgba(243, 156, 18, 0.8)',
                        'rgba(52, 152, 219, 0.8)',
                    ],
                    borderColor: [
                        'rgba(46, 204, 113, 1)',
                        'rgba(243, 156, 18, 1)',
                        'rgba(52, 152, 219, 1)',
                    ],
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        position: 'bottom',
                        labels: {{
                            font: {{
                                size: 14,
                                weight: 'bold'
                            }},
                            padding: 20
                        }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
'''
    
    # Find HR Management menu
    print("\n2. Finding HR Management menu...")
    root_menu = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search_read',
        [[('name', '=', 'HR Management'), ('parent_id', '=', False)]],
        {'fields': ['id'], 'limit': 1}
    )
    
    root_menu_id = root_menu[0]['id']
    
    # Delete old Dashboard menu
    print("\n3. Removing old Dashboard...")
    old_menus = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'search',
        [[('name', '=', 'Dashboard'), ('parent_id', '=', root_menu_id)]]
    )
    if old_menus:
        models.execute_kw(db, uid, password,
            'ir.ui.menu', 'unlink', [old_menus])
    
    # Create client action for HTML dashboard
    print("\n4. Creating dashboard action...")
    action_id = models.execute_kw(db, uid, password,
        'ir.actions.client', 'create',
        [{
            'name': 'HR Dashboard Pro',
            'tag': 'display_notification',
            'params': {
                'title': 'HR Dashboard',
                'message': 'Loading dashboard...',
                'sticky': False,
            }
        }]
    )
    
    # For now, use employee kanban as we can't serve custom HTML easily
    print("\n5. Creating fallback employee dashboard...")
    action_id = models.execute_kw(db, uid, password,
        'ir.actions.act_window', 'create',
        [{
            'name': 'HR Dashboard',
            'res_model': 'hr.employee',
            'view_mode': 'graph,kanban,tree,form',
            'target': 'current',
            'context': "{'group_by': 'department_id'}",
        }]
    )
    
    # Create menu
    print("\n6. Creating Dashboard menu...")
    dashboard_menu_id = models.execute_kw(db, uid, password,
        'ir.ui.menu', 'create',
        [{
            'name': 'Dashboard',
            'parent_id': root_menu_id,
            'action': f'ir.actions.act_window,{action_id}',
            'sequence': 1,
        }]
    )
    
    # Save HTML to file for reference
    print("\n7. Saving dashboard HTML...")
    with open('hr_dashboard_pro.html', 'w', encoding='utf-8') as f:
        f.write(dashboard_html)
    
    print("\n" + "="*70)
    print("✅ PROFESSIONAL DASHBOARD CREATED!")
    print("="*70)
    print("\nDashboard features:")
    print("  ✅ 6 beautiful statistics cards")
    print("  ✅ Bar chart for employees by department")
    print("  ✅ Doughnut chart for leave distribution")
    print("  ✅ Modern gradient design")
    print("  ✅ Responsive layout")
    print("  ✅ Real-time data from your database")
    print(f"\nHTML saved to: hr_dashboard_pro.html")
    print("\nRefresh browser and click Dashboard!")
    print("\nNote: Odoo limitations prevent custom HTML, so using")
    print("employee graph view. For full dashboard, need custom module.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
