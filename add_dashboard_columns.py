#!/usr/bin/env python3
"""Add missing columns to dashboard table directly via SQL"""
import psycopg2

# Neon database connection
host = "ep-falling-smoke-bdfpyimk.c-8.us-east-2.aws.neon.tech"
database = "neondb"
user = "neondb_owner"
password = "npg_vdSqE1iPCob2"
port = 5432

print("=" * 80)
print("ADDING DASHBOARD COLUMNS TO DATABASE")
print("=" * 80)

try:
    # Connect to database
    conn = psycopg2.connect(
        host=host,
        database=database,
        user=user,
        password=password,
        port=port,
        sslmode='require'
    )
    cur = conn.cursor()
    
    print("✅ Connected to PostgreSQL")
    
    # Check if table exists
    cur.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'hr_management_dashboard'
        );
    """)
    
    table_exists = cur.fetchone()[0]
    
    if not table_exists:
        print("❌ Table hr_management_dashboard does not exist!")
        print("Creating table...")
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS hr_management_dashboard (
                id SERIAL PRIMARY KEY,
                name VARCHAR,
                total_employees INTEGER DEFAULT 0,
                active_employees INTEGER DEFAULT 0,
                employees_on_leave INTEGER DEFAULT 0,
                inactive_employees INTEGER DEFAULT 0,
                total_departments INTEGER DEFAULT 0,
                approved_leaves INTEGER DEFAULT 0,
                pending_leaves INTEGER DEFAULT 0,
                attendance_count INTEGER DEFAULT 0,
                attendance_hours NUMERIC(16,2) DEFAULT 0,
                create_uid INTEGER,
                create_date TIMESTAMP,
                write_uid INTEGER,
                write_date TIMESTAMP
            );
        """)
        conn.commit()
        print("✅ Table created!")
    else:
        print("✅ Table exists")
    
    # Add columns if they don't exist
    columns_to_add = [
        ('active_employees', 'INTEGER DEFAULT 0'),
        ('employees_on_leave', 'INTEGER DEFAULT 0'),
        ('inactive_employees', 'INTEGER DEFAULT 0'),
        ('approved_leaves', 'INTEGER DEFAULT 0'),
        ('pending_leaves', 'INTEGER DEFAULT 0'),
    ]
    
    for col_name, col_type in columns_to_add:
        try:
            cur.execute(f"""
                ALTER TABLE hr_management_dashboard 
                ADD COLUMN IF NOT EXISTS {col_name} {col_type};
            """)
            conn.commit()
            print(f"✅ Column '{col_name}' added/verified")
        except Exception as e:
            print(f"⚠️  Column '{col_name}': {e}")
            conn.rollback()
    
    # Check all columns
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'hr_management_dashboard'
        ORDER BY ordinal_position;
    """)
    
    print("\n" + "=" * 80)
    print("TABLE STRUCTURE")
    print("=" * 80)
    
    for row in cur.fetchall():
        print(f"  {row[0]:30} {row[1]}")
    
    cur.close()
    conn.close()
    
    print("\n" + "=" * 80)
    print("🎉 DATABASE UPDATE COMPLETE!")
    print("=" * 80)
    print("\nNext step: Run deployment script")
    print("Command: python deploy_complete_hr_system.py")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
