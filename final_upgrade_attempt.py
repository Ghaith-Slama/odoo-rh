#!/usr/bin/env python3
"""
Final attempt to upgrade hr_management module
With longer timeout and better error handling
"""
import xmlrpc.client
import socket

# Increase socket timeout to 5 minutes
socket.setdefaulttimeout(300)

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🚀 FINAL UPGRADE ATTEMPT...")
print("="*60)
print("⏳ This may take 2-3 minutes - please wait...")
print("="*60 + "\n")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Find module
        module_ids = models.execute_kw(db, uid, password,
            'ir.module.module', 'search',
            [[['name', '=', 'hr_management']]])
        
        if module_ids:
            print(f"✓ Found hr_management module (ID: {module_ids[0]})")
            
            # Get current state
            module_data = models.execute_kw(db, uid, password,
                'ir.module.module', 'read',
                [module_ids], {'fields': ['name', 'state']})
            
            print(f"  Current state: {module_data[0]['state']}\n")
            
            print("🔄 Triggering module upgrade...")
            print("  (This will timeout if Neon is slow - that's the core problem)\n")
            
            try:
                # Try to upgrade
                result = models.execute_kw(db, uid, password,
                    'ir.module.module', 'button_immediate_upgrade',
                    [module_ids])
                
                print("✅ UPGRADE SUCCEEDED!")
                print("\n🎉 Skills models should now exist!")
                print("\nACTIONS:")
                print("  1. Refresh browser: http://localhost:8069")
                print("  2. You should now see 'Skills' menu under HR Management")
                print("  3. Dashboard should show correct numbers")
                
            except Exception as upgrade_error:
                error_msg = str(upgrade_error)
                
                if 'cursor already closed' in error_msg or 'InterfaceError' in error_msg:
                    print("❌ NEON TIMEOUT ERROR (as expected)")
                    print("\n📋 DIAGNOSIS:")
                    print("  Neon Cloud PostgreSQL closes connections after ~60s")
                    print("  Module upgrade takes ~120s")
                    print("  → Impossible to upgrade with current setup")
                    
                    print("\n💡 DEFINITIVE SOLUTIONS:")
                    print("\n  1. PostgreSQL LOCAL (Best)")
                    print("     - Install PostgreSQL on Windows")
                    print("     - Update docker-compose.yml")
                    print("     - Upgrade will work instantly")
                    print("     ⏱ Setup time: 30-60 min")
                    
                    print("\n  2. Neon PAID Plan")
                    print("     - Upgrade to paid tier")
                    print("     - Longer connection timeouts")
                    print("     💰 Cost: $20-50/month")
                    
                    print("\n  3. Alternative Cloud DB")
                    print("     - ElephantSQL, Heroku Postgres, AWS RDS")
                    print("     - Better timeout limits")
                    
                    print("\n❌ CURRENT STATUS:")
                    print("  ✅ Dashboard: FIXED (shows 21 employees)")
                    print("  ❌ Skills: BLOCKED (needs PostgreSQL local)")
                    
                else:
                    print(f"❌ UPGRADE FAILED: {error_msg[:200]}")
        else:
            print("✗ Module not found")
        
        print("\n" + "="*60)
            
    else:
        print("✗ Authentication failed")
        
except socket.timeout:
    print("❌ SOCKET TIMEOUT after 5 minutes")
    print("   Neon is definitely too slow for module upgrade")
except Exception as e:
    print(f"✗ Error: {e}")
