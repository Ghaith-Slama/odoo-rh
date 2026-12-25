#!/usr/bin/env python3
"""Debug why dashboard shows 0s"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print("Creating dashboard and checking values...")

# Create dashboard
dash_id = models.execute_kw(db, uid, password,
    'hr.management.dashboard', 'create', [{'name': 'Test'}])

print(f"Created dashboard ID: {dash_id}")

# Read it back
dash_data = models.execute_kw(db, uid, password,
    'hr.management.dashboard', 'read',
    [[dash_id]], {'fields': ['total_employees', 'active_employees', 'total_departments']})

print(f"Dashboard data: {dash_data}")

# Check field definitions
fields_info = models.execute_kw(db, uid, password,
    'hr.management.dashboard', 'fields_get',
    [], {'attributes': ['type', 'store', 'compute']})

print("\nField definitions:")
for field_name in ['total_employees', 'active_employees', 'total_departments']:
    if field_name in fields_info:
        f = fields_info[field_name]
        print(f"  {field_name}: store={f.get('store')}, compute={f.get('compute')}")

# Check actual employee count
emp_count = models.execute_kw(db, uid, password,
    'hr.employee', 'search_count', [[]])
print(f"\nActual employee count in database: {emp_count}")
