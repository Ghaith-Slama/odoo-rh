#!/usr/bin/env python3
import xmlrpc.client

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Get employees with employment_status
        emps = models.execute_kw(db, uid, password,
            'hr.employee', 'search_read',
            [[]], 
            {'fields': ['name', 'active', 'employment_status'], 'limit': 25})
        
        print("📊 EMPLOYEES STATUS:")
        print("="*60)
        
        active_count = 0
        on_leave_count = 0
        inactive_count = 0
        
        for emp in emps:
            status = emp.get('employment_status', 'N/A')
            active = emp.get('active', False)
            name = emp.get('name', 'Unknown')
            
            if status == 'active':
                active_count += 1
            elif status == 'on_leave':
                on_leave_count += 1
            elif status == 'inactive':
                inactive_count += 1
            
            print(f"{name:30} | active={active} | status={status}")
        
        print("="*60)
        print(f"SUMMARY:")
        print(f"  Active status: {active_count}")
        print(f"  On Leave status: {on_leave_count}")
        print(f"  Inactive status: {inactive_count}")
        print(f"  Total: {len(emps)}")
        
except Exception as e:
    print(f"Error: {e}")
