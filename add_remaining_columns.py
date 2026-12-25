#!/usr/bin/env python3
"""Add all missing dashboard columns"""
import psycopg2

host = "ep-falling-smoke-bdfpyimk.c-8.us-east-2.aws.neon.tech"
database = "neondb"
user = "neondb_owner"
password = "npg_vdSqE1iPCob2"
port = 5432

print("Adding remaining columns...")

try:
    conn = psycopg2.connect(host=host, database=database, user=user, password=password, port=port, sslmode='require')
    cur = conn.cursor()
    
    columns = [
        ('name', 'VARCHAR'),
        ('total_employees', 'INTEGER DEFAULT 0'),
        ('total_departments', 'INTEGER DEFAULT 0'),
        ('attendance_count', 'INTEGER DEFAULT 0'),
        ('attendance_hours', 'NUMERIC(16,2) DEFAULT 0'),
    ]
    
    for col_name, col_type in columns:
        try:
            cur.execute(f"ALTER TABLE hr_management_dashboard ADD COLUMN IF NOT EXISTS {col_name} {col_type};")
            conn.commit()
            print(f"✅ Column '{col_name}' added")
        except Exception as e:
            print(f"⚠️  {col_name}: {e}")
            conn.rollback()
    
    cur.close()
    conn.close()
    print("✅ All columns added!")
    
except Exception as e:
    print(f"❌ Error: {e}")
