#!/usr/bin/env python3
"""Test the attendance endpoint data"""

import sys
sys.path.insert(0, 'c:\\Users\\ASUS\\Desktop\\dashboar project')

from app import app
from flask import session

# Test with Flask test client
client = app.test_client()

print("=" * 60)
print("Testing Attendance Data in Templates")
print("=" * 60)

# First login
print("\n1. Login as test user...")
with client:
    # Login
    response = client.post('/', data={'user_id': 'ADEPT1127'}, follow_redirects=True)
    print(f"   ✓ Logged in")
    
    # Get attendance page
    print("\n2. Getting attendance page...")
    response = client.get('/attendance')
    html_content = response.get_data(as_text=True)
    
    # Check for summary cards
    print(f"   Status: {response.status_code}")
    
    checks = [
        ('✅ Present' in html_content, 'Present card'),
        ('❌ Absent' in html_content, 'Absent card'),
        ('🏖 Leave' in html_content, 'Leave card'),
        ('🌓 Half Day' in html_content, 'Half Day card'),
        ('<h3>' in html_content, 'Numbers in cards'),
    ]
    
    for passed, check_name in checks:
        status = "✓" if passed else "✗"
        print(f"   {status} {check_name}")
    
    # Look for actual numbers
    import re
    numbers = re.findall(r'<h3>(\d+)</h3>', html_content)
    if numbers:
        print(f"\n   Numbers found in page: {numbers}")
    else:
        print(f"\n   ✗ NO NUMBERS FOUND IN SUMMARY CARDS")
    
    # Check table
    print("\n3. Checking table data...")
    if '<table' in html_content:
        print("   ✓ Table found in HTML")
        rows = re.findall(r'<td>([^<]+)</td>', html_content)[:10]
        if rows:
            print(f"   ✓ Table has {len(rows)} data cells")
            print(f"   First few cells: {rows[:5]}")
        else:
            print("   ✗ No table data cells found")
    else:
        print("   ✗ No table found in HTML")

print("\n" + "=" * 60)
print("Test Complete")
print("=" * 60)
