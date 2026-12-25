#!/usr/bin/env python3
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        # Quick count
        active = models.execute_kw(db, uid, password,
            'hr.employee', 'search_count', 
            [[('employment_status', '=', 'active')]])
        
        print(f"Active Employees (employment_status='active'): {active}")
        
        if active == 20:
            print("✅ Correct! Dashboard will show 20 active employees")
        
except Exception as e:
    print(f"Error: {str(e)[:100]}")
