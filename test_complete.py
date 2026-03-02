#!/usr/bin/env python3
"""Complete test of the app.py functionality"""

import sys
sys.path.insert(0, 'c:\\Users\\ASUS\\Desktop\\dashboar project')

from app import app, get_attendance, get_current_user
import pandas as pd
from flask import session

# Test 1: Check if app loads
print("=" * 60)
print("TEST 1: Flask App Loaded")
print("=" * 60)
print(f"✓ App loaded successfully: {app.name}")
print()

# Test 2: Check attendance data
print("=" * 60)
print("TEST 2: Attendance Data Retrieval")
print("=" * 60)
df = get_attendance()
print(f"✓ Total records: {len(df)}")
print(f"✓ Columns: {list(df.columns)}")
print(f"\nAttendance Summary:")
summary = df['Attendance'].value_counts().to_dict()
for status, count in sorted(summary.items(), key=lambda x: x[1], reverse=True):
    print(f"  {status}: {count}")
print()

# Test 3: Check if date parsing works
print("=" * 60)
print("TEST 3: Date Parsing")
print("=" * 60)
if 'Date' in df.columns:
    print(f"✓ Date column exists")
    print(f"  First date: {df['Date'].iloc[0]}")
    print(f"  Last date: {df['Date'].iloc[-1]}")
    print(f"  Null dates: {df['Date'].isna().sum()}")
else:
    print("✗ Date column missing!")
print()

# Test 4: Check pivot table for users
print("=" * 60)
print("TEST 4: Pivot Table for Users")
print("=" * 60)
if "Employee User ID" in df.columns and "Attendance" in df.columns:
    pivot = pd.pivot_table(
        df,
        index="Employee User ID",
        columns="Attendance",
        aggfunc="size",
        fill_value=0
    ).reset_index()
    print(f"✓ Pivot created with {len(pivot)} users")
    print(f"✓ Columns in pivot: {list(pivot.columns)}")
    print(f"\nSample user data:")
    print(pivot.head(3).to_string())
else:
    print("✗ Required columns missing for pivot!")
print()

# Test 5: Check users sheet
print("=" * 60)
print("TEST 5: Users Sheet")
print("=" * 60)
from app import users_sheet
try:
    users_df = pd.DataFrame(users_sheet.get_all_records())
    users_df.columns = users_df.columns.str.strip()
    print(f"✓ Users loaded: {len(users_df)}")
    print(f"✓ Columns: {list(users_df.columns)}")
    print(f"\nRoles distribution:")
    print(users_df['Role'].value_counts().to_string())
except Exception as e:
    print(f"✗ Error: {e}")
print()

print("=" * 60)
print("✓ ALL TESTS COMPLETED")
print("=" * 60)
