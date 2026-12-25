#!/usr/bin/env python3
"""
Script to upgrade hr_management module via XML-RPC
"""
import xmlrpc.client

# Configuration
url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"  # Replace with actual admin password if different

try:
    # Authenticate
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}")
        
        # Get models proxy
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Find hr_management module
        module_ids = models.execute_kw(db, uid, password,
            'ir.module.module', 'search',
            [[['name', '=', 'hr_management']]])
        
        if module_ids:
            print(f"✓ Found hr_management module (ID: {module_ids[0]})")
            
            # Trigger upgrade
            models.execute_kw(db, uid, password,
                'ir.module.module', 'button_immediate_upgrade',
                [module_ids])
            
            print("✓ Module upgrade triggered successfully!")
            print("\nNOTE: You may need to:")
            print("1. Refresh your browser (F5)")
            print("2. Clear browser cache (Ctrl+Shift+R)")
            print("3. The 'Skills' menu should now appear under HR Management")
            
        else:
            print("✗ Module hr_management not found")
    else:
        print("✗ Authentication failed - check username/password")
        
except Exception as e:
    print(f"✗ Error: {e}")
    print("\nTroubleshooting:")
    print("- Make sure Odoo is running: docker ps")
    print("- Check if http://localhost:8069 is accessible")
    print("- Verify admin password is correct")
