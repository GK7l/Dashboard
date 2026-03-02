#!/usr/bin/env python3
"""Diagnostic script to check Google Sheets connectivity and data."""

import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
import json

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

try:
    creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    print("✓ Google Sheets authentication successful")
except Exception as e:
    print(f"✗ Google Sheets authentication failed: {e}")
    exit(1)

SHEET_ID = "1RqzWe2MvPx2LH71YtCWay4I0Jritgtu86IU92_YgAWo"

try:
    spreadsheet = client.open_by_key(SHEET_ID)
    print(f"✓ Connected to spreadsheet: {spreadsheet.title}")
except Exception as e:
    print(f"✗ Failed to open spreadsheet: {e}")
    exit(1)

# Check each worksheet
worksheets_to_check = [
    ("Employee data", "attendance_sheet"),
    ("User_details", "users_sheet"),
]

for sheet_name, sheet_type in worksheets_to_check:
    print(f"\n--- Checking: {sheet_name} ---")
    try:
        sheet = spreadsheet.worksheet(sheet_name)
        print(f"  ✓ Worksheet found")
        
        # Get all records
        all_records = sheet.get_all_records()
        print(f"  Total records: {len(all_records)}")
        
        if len(all_records) > 0:
            print(f"  Columns: {list(all_records[0].keys())}")
            print(f"  First record: {all_records[0]}")
        else:
            print(f"  ✗ No data in worksheet!")
            # Check headers
            header_row = sheet.row_values(1)
            print(f"  Headers found: {header_row}")
            
    except Exception as e:
        print(f"  ✗ Error: {e}")

print("\n✓ Diagnosis complete")
