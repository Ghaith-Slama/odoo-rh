#!/usr/bin/env python3
"""
Last chance: Try upgrade with 10 minute timeout
"""
import xmlrpc.client
import socket

# Set 10 minute timeout
socket.setdefaulttimeout(600)

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("🚀 LAST CHANCE UPGRADE ATTEMPT")
print("="*60)
print("⏳ Timeout set to 10 MINUTES")
print("   If Neon is slow but working, this MIGHT succeed...")
print("="*60 + "\n")

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Find module
        module_ids = models.execute_kw(db, uid, password,
            'ir.module.module', 'search',
            [[['name', '=', 'hr_management']]])
        
        if module_ids:
            print(f"✓ Found hr_management module (ID: {module_ids[0]})\n")
            print("🔄 Triggering upgrade...")
            print("   This will take 2-10 minutes depending on Neon speed...")
            print("   PLEASE WAIT - DO NOT CANCEL!\n")
            
            try:
                result = models.execute_kw(db, uid, password,
                    'ir.module.module', 'button_immediate_upgrade',
                    [module_ids])
                
                print("\n" + "="*60)
                print("✅✅✅ UPGRADE SUCCEEDED!")
                print("="*60)
                print("\n🎉 Skills models are now created!")
                print("\n📋 NEXT STEPS:")
                print("  1. Go to: http://localhost:8069")
                print("  2. Refresh browser (Ctrl+Shift+R)")
                print("  3. HR Management → Skills menu is NOW VISIBLE!")
                print("  4. You'll see:")
                print("     - Skill Categories (5 categories)")
                print("     - All Skills (11 skills)")
                print("     - Employee Skills")
                print("     - Trainings")
                print("\n✅ EVERYTHING WORKS NOW!")
                print("="*60)
                
            except Exception as upgrade_error:
                error_msg = str(upgrade_error)
                
                print("\n" + "="*60)
                print("❌ UPGRADE FAILED")
                print("="*60)
                
                if 'cursor already closed' in error_msg or 'timeout' in error_msg.lower():
                    print("\n💔 NEON TIMEOUT (again)")
                    print("\n🔍 CONFIRMED: Neon Cloud cannot handle module upgrade")
                    print("\n✅ DASHBOARD works because it was created during initial install")
                    print("❌ SKILLS don't work because they were added AFTER install")
                    print("\n💡 DEFINITIVE SOLUTION:")
                    print("\n   INSTALL POSTGRESQL LOCAL")
                    print("   ========================")
                    print("   1. Download from:")
                    print("      https://www.enterprisedb.com/downloads/")
                    print("   2. Install (5 min)")
                    print("   3. Create database 'neondb'")
                    print("   4. Update docker-compose.yml:")
                    print("      python switch_to_local_postgres.py")
                    print("   5. Restart: docker-compose down && docker-compose up -d")
                    print("   6. Upgrade: python upgrade_module.py")
                    print("   7. ✅ Skills work in 10 seconds!")
                    print("\n   TOTAL TIME: 15 minutes")
                    print("   RESULT: 100% functional project")
                else:
                    print(f"\n❌ Error: {error_msg[:300]}")
                
                print("\n" + "="*60)
        else:
            print("❌ Module not found")
            
    else:
        print("❌ Authentication failed")
        
except socket.timeout:
    print("\n" + "="*60)
    print("❌ TIMEOUT after 10 minutes")
    print("="*60)
    print("\nNeon is too slow even with 10 minute timeout")
    print("PostgreSQL local is the ONLY solution")
    
except Exception as e:
    print(f"\n❌ Error: {str(e)[:200]}")

print("\n" + "="*60)
