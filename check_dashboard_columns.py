#!/usr/bin/env python3
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

try:
    conn = psycopg2.connect(
        host="ep-falling-smoke-bdfpyimk.c-8.us-east-2.aws.neon.tech",
        database="neondb",
        user=os.getenv('PGUSER'),
        password=os.getenv('PGPASSWORD'),
        sslmode="require"
    )
    
    cur = conn.cursor()
    
    # Check columns in hr_management_dashboard table
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns
        WHERE table_name = 'hr_management_dashboard'
        ORDER BY ordinal_position;
    """)
    
    columns = cur.fetchall()
    
    print("Current columns in hr_management_dashboard table:")
    for col_name, col_type in columns:
        print(f"  - {col_name}: {col_type}")
    
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")
