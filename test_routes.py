#!/usr/bin/env python3
"""Test the Flask app routes"""

import sys
sys.path.insert(0, 'c:\\Users\\ASUS\\Desktop\\dashboar project')

from app import app

# Test with Flask test client
client = app.test_client()

print("=" * 60)
print("Testing Flask Routes")
print("=" * 60)

# Test 1: Login page
print("\n1. Testing GET /")
response = client.get('/')
print(f"   Status: {response.status_code}")
print(f"   Content-Type: {response.content_type}")
if 'User ID' in response.get_data(as_text=True):
    print("   ✓ Login page loaded")
else:
    print("   ✗ Login page missing content")

# Test 2: Debug endpoint
print("\n2. Testing GET /debug")
response = client.get('/debug')
print(f"   Status: {response.status_code}")
data = response.get_json()
if data:
    print(f"   ✓ Debug endpoint returns JSON")
    print(f"   - Attendance: {data.get('attendance', {}).get('status')}")
    print(f"   - Users: {data.get('users', {}).get('status')}")
    print(f"   - Production: {data.get('production', {}).get('status')}")

# Test 3: Login with test user
print("\n3. Testing POST / (Login)")
response = client.post('/', data={
    'user_id': 'ADEPT1127'
})
print(f"   Status: {response.status_code}")
if response.status_code == 302:
    print(f"   ✓ Redirect to: {response.location}")
else:
    print(f"   Response: {response.get_data(as_text=True)[:200]}")

# Test 4: Protected route (should redirect without session)
print("\n4. Testing GET /attendance (protected, no session)")
response = client.get('/attendance')
print(f"   Status: {response.status_code}")
if response.status_code == 302:
    print(f"   ✓ Redirected to login: {response.location}")

# Test 5: Login then access dashboard
print("\n5. Testing Login Flow")
with client:
    response = client.post('/', data={'user_id': 'ADEPT1127'}, follow_redirects=False)
    print(f"   Login response: {response.status_code}")
    
    # Check session
    from flask import session as flask_session
    if 'user_id' in flask_session:
        print(f"   ✓ Session set: user_id={flask_session.get('user_id')}")
    
    # Try accessing dashboard
    response = client.get('/dashboard_user')
    print(f"   Dashboard response: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Dashboard accessible")

print("\n" + "=" * 60)
print("✓ Route Testing Complete")
print("=" * 60)
