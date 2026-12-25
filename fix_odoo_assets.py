#!/usr/bin/env python3
"""Fix Odoo missing assets/filestore issue"""
import xmlrpc.client
import time

url = 'http://localhost:8069'
db = 'neondb'
username = 'admin'
password = 'admin'

print("🔧 Fixing Odoo assets and filestore...")
print("=" * 60)

try:
    # Wait for Odoo to be responsive
    print("⏳ Waiting for Odoo to respond...")
    time.sleep(5)
    
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    
    # Try to authenticate
    print("🔑 Authenticating...")
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Authentication failed!")
        exit(1)
    
    print(f"✅ Connected (User ID: {uid})")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Clear ir.attachment cache (force regeneration)
    print("\n🗑️  Clearing attachment cache...")
    attachment_ids = models.execute_kw(db, uid, password,
        'ir.attachment', 'search',
        [[('res_model', '=', 'ir.ui.view'), ('type', '=', 'binary')]])
    
    if attachment_ids:
        # Delete cached assets to force regeneration
        models.execute_kw(db, uid, password,
            'ir.attachment', 'unlink',
            [attachment_ids[:50]])  # Delete first 50 cached assets
        print(f"✅ Cleared {min(len(attachment_ids), 50)} cached assets")
    
    print("\n✅ Assets cleared! Odoo will regenerate them on next page load.")
    print("\n" + "=" * 60)
    print("🌐 NOW OPEN: http://localhost:8069")
    print("👤 Login: admin / admin")
    print("⚠️  First load might be slow (regenerating assets)")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\n📝 Manual fix:")
    print("   1. Open http://localhost:8069")
    print("   2. If blank page, wait 30 seconds and refresh")
    print("   3. If still blank, clear browser cache (Ctrl+Shift+Delete)")
    print("   4. Try different browser (Chrome/Firefox)")
