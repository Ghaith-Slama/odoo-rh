#!/usr/bin/env python3
import xmlrpc.client
import os
from datetime import datetime, timedelta

# Neon DB connection
url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

try:
    # Authenticate
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    print(f"✓ Authenticated as user ID: {uid}")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # 1. Check attendance records from last 30 days
    date_from = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d 00:00:00')
    print(f"\n--- Attendance Records (from {date_from}) ---")
    
    attendance_ids = models.execute_kw(db, uid, password,
        'hr.attendance', 'search',
        [[('check_in', '>=', date_from)]])
    
    print(f"Total attendance records: {len(attendance_ids)}")
    
    if attendance_ids:
        # Get details of first few records
        attendances = models.execute_kw(db, uid, password,
            'hr.attendance', 'read',
            [attendance_ids[:5]],
            {'fields': ['employee_id', 'check_in', 'check_out', 'worked_hours']})
        
        print(f"\nSample records:")
        total_hours = 0
        for att in attendances:
            emp_name = att['employee_id'][1] if att['employee_id'] else 'Unknown'
            check_in = att['check_in']
            check_out = att['check_out'] or 'Still working'
            hours = att['worked_hours']
            total_hours += hours
            print(f"  - {emp_name}: {check_in} → {check_out} ({hours:.2f}h)")
        
        # Get total hours from all records
        all_attendances = models.execute_kw(db, uid, password,
            'hr.attendance', 'read',
            [attendance_ids],
            {'fields': ['worked_hours']})
        
        total_hours_all = sum(a['worked_hours'] for a in all_attendances)
        print(f"\nTotal hours worked (all records): {total_hours_all:.2f}h")
    
    # 2. Create and check dashboard
    print(f"\n--- Dashboard Test ---")
    
    dashboard_id = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'create',
        [{}])
    
    print(f"✓ Dashboard created with ID: {dashboard_id}")
    
    # Read dashboard values
    dashboard = models.execute_kw(db, uid, password,
        'hr.management.dashboard', 'read',
        [[dashboard_id]],
        {'fields': [
            'total_employees', 'active_employees', 'employees_on_leave',
            'inactive_employees', 'total_departments', 'pending_leaves',
            'approved_leaves', 'attendance_count', 'attendance_hours'
        ]})[0]
    
    print(f"\n✓ Dashboard Statistics:")
    print(f"  Total Employees: {dashboard['total_employees']}")
    print(f"  Active Employees: {dashboard['active_employees']}")
    print(f"  Employees On Leave: {dashboard['employees_on_leave']}")
    print(f"  Inactive Employees: {dashboard['inactive_employees']}")
    print(f"  Total Departments: {dashboard['total_departments']}")
    print(f"  Pending Time Off: {dashboard['pending_leaves']}")
    print(f"  Approved Time Off: {dashboard['approved_leaves']}")
    print(f"  Attendance Count: {dashboard['attendance_count']}")
    print(f"  Attendance Hours: {dashboard['attendance_hours']:.2f}h")
    
    if dashboard['attendance_count'] > 0:
        print(f"\n✓✓✓ SUCCESS! Attendance showing: {dashboard['attendance_count']} records with {dashboard['attendance_hours']:.2f} hours")
    else:
        print(f"\n✗ PROBLEM: Attendance still showing 0")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
