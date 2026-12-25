#!/usr/bin/env python3
"""
Script to switch from Neon Cloud to Local PostgreSQL
"""
import os

print("🔧 SWITCHING TO LOCAL POSTGRESQL")
print("="*60)

# Check if docker-compose.yml exists
if not os.path.exists('docker-compose.yml'):
    print("❌ docker-compose.yml not found!")
    print("   Make sure you're in C:\\Users\\user\\Desktop\\odoo-rh\\")
    exit(1)

print("✓ Found docker-compose.yml\n")

# Backup original
print("Step 1: Creating backup...")
with open('docker-compose.yml', 'r') as f:
    original_content = f.read()

with open('docker-compose.yml.neon.backup', 'w') as f:
    f.write(original_content)
print("  ✓ Backup saved as: docker-compose.yml.neon.backup\n")

# Ask for PostgreSQL password
print("="*60)
print("❓ QUESTION:")
print("="*60)
password = input("Enter your PostgreSQL password (default: admin123): ").strip()
if not password:
    password = "admin123"

print(f"\n✓ Using password: {password}\n")

# Create new docker-compose.yml
new_content = f"""services:
  odoo:
    image: odoo:17.0
    ports:
      - "8069:8069"
    environment:
      HOST: host.docker.internal
      PORT: 5432
      USER: postgres
      PASSWORD: {password}
    volumes:
      - odoo-web-data:/var/lib/odoo
      - ./custom_addons:/mnt/extra-addons
    extra_hosts:
      - "host.docker.internal:host-gateway"

volumes:
  odoo-web-data:
"""

print("Step 2: Writing new docker-compose.yml...")
with open('docker-compose.yml', 'w') as f:
    f.write(new_content)
print("  ✓ docker-compose.yml updated!\n")

print("="*60)
print("✅ CONFIGURATION COMPLETE!")
print("="*60)
print("\n📋 NEXT STEPS:")
print("\n1. Make sure PostgreSQL is installed and running")
print("   - PostgreSQL 15 from: https://www.enterprisedb.com/downloads/")
print("   - Service 'postgresql-x64-15' should be running")
print("\n2. Create database 'neondb':")
print("   cd \"C:\\Program Files\\PostgreSQL\\15\\bin\"")
print("   psql -U postgres")
print("   CREATE DATABASE neondb;")
print("   \\q")
print("\n3. Restart Docker containers:")
print("   docker-compose down")
print("   docker-compose up -d")
print("\n4. Wait 30 seconds, then upgrade module:")
print("   python upgrade_module.py")
print("\n5. Open browser:")
print("   http://localhost:8069")
print("   → HR Management → Dashboard")
print("   → HR Management → Skills")
print("\n✅ EVERYTHING WILL WORK! No more timeouts!")
print("="*60)
