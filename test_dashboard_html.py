#!/usr/bin/env python3
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Create dashboard
    dashboard_id = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'create', [{}])
    
    # Read HTML field
    dashboard = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'read',
        [[dashboard_id]], {'fields': ['dashboard_html']})[0]
    
    html = dashboard.get('dashboard_html', '')
    
    if html and len(html) > 100:
        print(f"✅ HTML Generated: {len(html)} characters")
        print(f"✅ Contains 'Chart.js': {'Chart.js' in html}")
        print(f"✅ Contains 'gradient': {'gradient' in html}")
        print(f"\nFirst 500 chars:\n{html[:500]}")
    else:
        print(f"❌ HTML too short or empty: {len(html)} chars")
        print(f"Content: {html}")
        
except Exception as e:
    print(f"Error: {e}")
