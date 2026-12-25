#!/usr/bin/env python3
"""
Check if PostgreSQL is installed and ready
"""
import subprocess
import os

print("🔍 CHECKING POSTGRESQL INSTALLATION")
print("="*60)

# Check 1: PostgreSQL directory
print("\n1. Checking PostgreSQL directory...")
postgres_paths = [
    r"C:\Program Files\PostgreSQL\15",
    r"C:\Program Files\PostgreSQL\14",
    r"C:\Program Files\PostgreSQL\16",
]

postgres_found = False
postgres_path = None

for path in postgres_paths:
    if os.path.exists(path):
        postgres_found = True
        postgres_path = path
        print(f"  ✓ PostgreSQL found at: {path}")
        break

if not postgres_found:
    print("  ❌ PostgreSQL NOT installed!")
    print("\n📥 DOWNLOAD & INSTALL:")
    print("  1. Go to: https://www.enterprisedb.com/downloads/postgres-postgresql-downloads")
    print("  2. Download: PostgreSQL 15.x for Windows x86-64")
    print("  3. Run installer")
    print("  4. Password: admin123 (or your choice)")
    print("  5. Port: 5432")
    print("  6. Install all components")
    print("\n⏱ Installation time: ~5 minutes")
    print("="*60)
    exit(1)

# Check 2: psql command
print("\n2. Checking psql command...")
try:
    result = subprocess.run(
        [os.path.join(postgres_path, 'bin', 'psql.exe'), '--version'],
        capture_output=True,
        text=True,
        timeout=5
    )
    if result.returncode == 0:
        print(f"  ✓ psql version: {result.stdout.strip()}")
    else:
        print("  ⚠ psql found but error running it")
except Exception as e:
    print(f"  ⚠ Could not run psql: {str(e)[:50]}")

# Check 3: PostgreSQL service
print("\n3. Checking PostgreSQL service...")
try:
    result = subprocess.run(
        ['sc', 'query', 'postgresql-x64-15'],
        capture_output=True,
        text=True,
        timeout=5
    )
    
    if 'RUNNING' in result.stdout:
        print("  ✓ PostgreSQL service is RUNNING")
    elif 'STOPPED' in result.stdout:
        print("  ⚠ PostgreSQL service is STOPPED")
        print("\n  🔧 TO START:")
        print("  1. Open 'Services' (search in Windows)")
        print("  2. Find 'postgresql-x64-15'")
        print("  3. Right-click → Start")
        print("\n  OR run as admin:")
        print("  net start postgresql-x64-15")
    else:
        print("  ⚠ Could not determine service status")
except Exception as e:
    print(f"  ⚠ Error checking service: {str(e)[:50]}")

# Check 4: Can connect?
print("\n4. Testing connection...")
print("  (This will prompt for password if PostgreSQL is set up)")

psql_path = os.path.join(postgres_path, 'bin', 'psql.exe')
print(f"\n  Run this command to test:")
print(f'  "{psql_path}" -U postgres -c "SELECT version();"')

print("\n" + "="*60)
print("📋 NEXT STEPS:")
print("="*60)

if postgres_found:
    print("\n✅ PostgreSQL is installed!")
    print("\n1. Create database 'neondb':")
    print(f'   "{psql_path}" -U postgres')
    print("   Password: (your postgres password)")
    print("   CREATE DATABASE neondb;")
    print("   \\q")
    print("\n2. Update docker-compose.yml:")
    print("   python switch_to_local_postgres.py")
    print("\n3. Restart Docker:")
    print("   docker-compose down")
    print("   docker-compose up -d")
    print("\n4. Upgrade module:")
    print("   python upgrade_module.py")
    print("\n✅ Dashboard + Skills will work!")
else:
    print("\n❌ Install PostgreSQL first!")
    print("   See: SETUP_POSTGRESQL_LOCAL.md")

print("="*60)
