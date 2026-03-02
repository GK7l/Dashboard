# 🛠️ Office Dashboard – Bug Fix Guide

## ❌ Problems Found & ✅ Fixes Applied

---

### 🔴 Problem 1 — Login did NOT route by role (MAIN BUG)
**Root cause in `app.py` (line 46):**
```python
# OLD — always sent everyone to /attendance
return redirect("/attendance")

# FIXED — reads Role from Users sheet, routes to correct dashboard
role = user.get("Role", "User").strip().lower()
if role == "om":     return redirect("/dashboard_om")
elif role == "lead": return redirect("/dashboard_lead")
elif role == "sme":  return redirect("/dashboard_sme")
elif role == "team": return redirect("/dashboard_team")
else:                return redirect("/dashboard_user")
```

---

### 🔴 Problem 2 — Missing routes caused 404 errors
The original `app.py` was **missing these routes entirely**:
| Route | Fix |
|-------|-----|
| `/logout` | Added — clears session and redirects to `/` |
| `/dashboard_om` | Added |
| `/dashboard_lead` | Added |
| `/dashboard_sme` | Added |
| `/dashboard_team` | Added |
| `/dashboard_user` | Added |
| `/users_details` | Added — reads Users sheet |
| `/production` | Added — reads Production sheet |
| `/profile` | Added — reads & updates Users sheet |
| `/download/users` | Added — exports Users sheet to Excel |

---

### 🔴 Problem 3 — Buttons not showing on dashboards
The dashboard HTML files had buttons but **Bootstrap JS was loaded AFTER** the nav elements. Also the dropdown `<a>` tag was missing `href="#"` required by Bootstrap 5. Fixed all dashboards.

---

### 🔴 Problem 4 — No `@login_required` protection
Any URL could be accessed without logging in. Added `@login_required` decorator to all routes.

---

### 🟡 Problem 5 — Login showed blank page on wrong User ID
Added `{% if error %}` block to `login.html` to display error messages.

---

### 🟡 Problem 6 — attendance.html had no Back button / navbar
Added proper navbar with a **⬅ Dashboard** button that sends each role back to their own dashboard using `{{ back_url }}` passed from the route.

---

## 📁 How to Apply the Fix

Replace the files in your Flask project:

```
your_flask_project/
├── app.py                         ← replace with fixed/app.py
└── templates/
    ├── login.html                 ← replace with fixed/templates/login.html
    ├── attendance.html            ← replace with fixed/templates/attendance.html
    ├── dashboard_team.html        ← replace with fixed/templates/dashboard_team.html
    ├── dashboard_om.html          ← replace with fixed/templates/dashboard_om.html
    ├── dashboard_lead.html        ← replace with fixed/templates/dashboard_lead.html
    ├── dashboard_sme.html         ← replace with fixed/templates/dashboard_sme.html
    ├── dashboard_user.html        ← replace with fixed/templates/dashboard_user.html
    ├── users_details.html         ← replace with fixed/templates/users_details.html
    ├── production.html            ← replace with fixed/templates/production.html
    └── profile.html               ← replace with fixed/templates/profile.html
```

---

## 📋 Required Google Sheets Structure

### Sheet: `Users`
| User id | Name | Usernames | Role | SME | Email | Photo |
|---------|------|-----------|------|-----|-------|-------|

**Role values must be exactly** (case-insensitive): `om`, `lead`, `sme`, `team`, `user`

### Sheet: `Employee data`
| Date | Employee User ID | Attendance |
|------|-----------------|------------|
Attendance values: `Present`, `Absent`, `Leave`, `Half Day`

### Sheet: `Production`
| User id | Production |
|---------|------------|

---

## 🚦 Role → Dashboard Routing

| Role in sheet | Redirects to | Buttons shown |
|---------------|-------------|---------------|
| `om` | `/dashboard_om` | Attendance, Users Details, Production |
| `lead` | `/dashboard_lead` | Team Attendance, Team Production |
| `sme` | `/dashboard_sme` | Attendance, Production |
| `team` | `/dashboard_team` | **Users Details ✅, Team Attendance ✅, Team Production ✅** |
| `user` | `/dashboard_user` | My Attendance |