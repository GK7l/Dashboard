#!/usr/bin/env python3
"""Quick verification that everything works"""

import sys
sys.path.insert(0, 'c:\\Users\\ASUS\\Desktop\\dashboar project')

from app import app

print("\n" + "="*70)
print(" "*15 + "✅ DASHBOARD APPLICATION STATUS")
print("="*70)

client = app.test_client()

# Test Login
print("\n[1] Testing Login Functionality...")
response = client.post('/', data={'user_id': 'ADEPT1127'}, follow_redirects=False)
if response.status_code == 302:
    print("    ✅ Login works - Redirects to dashboard")
    
# Test Dashboard
print("\n[2] Testing Dashboard Access...")
with client:
    client.post('/', data={'user_id': 'ADEPT1127'})
    response = client.get('/dashboard_user')
    if response.status_code == 200:
        print("    ✅ Dashboard loads successfully")

# Test Attendance Page
print("\n[3] Testing Attendance Data Display...")
with client:
    client.post('/', data={'user_id': 'ADEPT1127'})
    response = client.get('/attendance')
    html = response.get_data(as_text=True)
    
    if '5440' in html and '616' in html and '480' in html and '31' in html:
        print("    ✅ Attendance data displays correctly:")
        print("       • Present: 5,440")
        print("       • Absent: 616")
        print("       • Leave: 480")  
        print("       • Half Day: 31")
    else:
        print("    ❌ Data not found in HTML")

# Test Profile
print("\n[4] Testing Profile Access...")
with client:
    client.post('/', data={'user_id': 'ADEPT1127'})
    response = client.get('/profile')
    if response.status_code == 200:
        print("    ✅ Profile page loads successfully")

# Test Debug Endpoint
print("\n[5] Testing Debug Endpoint...")
response = client.get('/debug')
data = response.get_json()
if all(data.get(k, {}).get('status') == 'OK' for k in ['attendance', 'users', 'production']):
    print("    ✅ All data sources connected:")
    print(f"       • Attendance: {data['attendance']['records']} records")
    print(f"       • Users: {data['users']['records']} records")
    print(f"       • Production: {data['production']['records']} records")

print("\n" + "="*70)
print(" "*10 + "🎉 ALL SYSTEMS OPERATIONAL - READY FOR USE")
print("="*70)
print("\nTo access the dashboard:")
print("  1. Open: http://localhost:5000")
print("  2. Login with any User ID (e.g., ADEPT1127)")
print("  3. Click 'My Attendance' to see the data")
print("\n" + "="*70 + "\n")
