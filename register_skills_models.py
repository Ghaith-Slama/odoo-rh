#!/usr/bin/env python3
"""
Register Skills models in Odoo ir.model registry
This creates the model definitions so Odoo knows they exist
"""
import xmlrpc.client
import time

url = "http://localhost:8069"
db = "neondb"
username = "admin"
password = "admin"

print("⏳ Waiting for Odoo to restart...")
time.sleep(30)

print("\n🔧 REGISTERING SKILLS MODELS...")
print("="*60)

try:
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if uid:
        print(f"✓ Authenticated as user ID: {uid}\n")
        models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # Try to create ir.model records for our custom models
        print("Step 1: Registering models in ir.model...")
        
        models_to_register = [
            {
                'name': 'hr.skill.custom.category',
                'model': 'hr.skill.custom.category',
                'info': 'Skill Category',
                'state': 'manual',
            },
            {
                'name': 'hr.skill.custom',
                'model': 'hr.skill.custom',
                'info': 'Skill',
                'state': 'manual',
            },
            {
                'name': 'hr.skill.level.custom',
                'model': 'hr.skill.level.custom',
                'info': 'Skill Level',
                'state': 'manual',
            },
            {
                'name': 'hr.employee.skill.custom',
                'model': 'hr.employee.skill.custom',
                'info': 'Employee Skill',
                'state': 'manual',
            },
            {
                'name': 'hr.training',
                'model': 'hr.training',
                'info': 'Training',
                'state': 'manual',
            },
        ]
        
        for model_def in models_to_register:
            try:
                # Check if already exists
                existing = models.execute_kw(db, uid, password,
                    'ir.model', 'search',
                    [[['model', '=', model_def['model']]]])
                
                if existing:
                    print(f"  ✓ {model_def['model']} already registered")
                else:
                    # Try to create
                    model_id = models.execute_kw(db, uid, password,
                        'ir.model', 'create', [model_def])
                    print(f"  ✓ Registered {model_def['model']} (ID: {model_id})")
                    
            except Exception as e:
                error_msg = str(e)
                if 'not allowed' in error_msg or 'access' in error_msg.lower():
                    print(f"  ✗ {model_def['model']}: Permission denied")
                else:
                    print(f"  ✗ {model_def['model']}: {error_msg[:80]}")
        
        print("\n" + "="*60)
        print("⚠ NOTE:")
        print("  Registering in ir.model is NOT enough!")
        print("  Odoo needs to CREATE SQL TABLES via module upgrade")
        print("\n💡 REAL SOLUTION:")
        print("  The only way to create Skills interface is:")
        print("  1. Fix Neon timeout issue, OR")
        print("  2. Use PostgreSQL local")
        print("\n  Without SQL tables, models can't store data")
        print("="*60)
            
    else:
        print("✗ Authentication failed")
        
except Exception as e:
    print(f"✗ Error: {e}")
