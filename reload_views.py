#!/usr/bin/env python3
"""
Script to reload views without full module upgrade
"""
import xmlrpc.client

# Configuration
url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

try:
    # Wait for Odoo to start
    import time
    print("Waiting for Odoo to start...")
    time.sleep(25)
    
    # Authenticate
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}")
        
        # Get models proxy
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Clear view cache - this forces Odoo to reload views from XML files
        print("Clearing view cache...")
        models.execute_kw(db, uid, password,
            'ir.ui.view', 'clear_caches', [])
        
        print("✓ View cache cleared!")
        
        # Check if Skills menu items exist
        print("\nChecking Skills menu items...")
        menu_ids = models.execute_kw(db, uid, password,
            'ir.ui.menu', 'search_read',
            [[['name', '=', 'Skills']]],
            {'fields': ['name', 'parent_id', 'action']})
        
        if menu_ids:
            print(f"✓ Found Skills menu: {menu_ids}")
        else:
            print("⚠ Skills menu not found yet - module needs update")
            
        # Check employee skill model
        print("\nChecking hr.employee.skill.custom model...")
        try:
            count = models.execute_kw(db, uid, password,
                'hr.employee.skill.custom', 'search_count', [[]])
            print(f"✓ Model hr.employee.skill.custom exists - {count} records")
        except Exception as e:
            print(f"⚠ Error accessing model: {e}")
        
        print("\n" + "="*60)
        print("NEXT STEPS:")
        print("1. Open browser and go to: http://localhost:8069")
        print("2. Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)")
        print("3. Click Settings → Activate Developer Mode")
        print("4. Go to Settings → Technical → User Interface → Menu Items")
        print("5. Search for 'Skills' to verify menu exists")
        print("6. If still not visible, the module needs upgrade (but Neon timeout prevents it)")
        print("="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
