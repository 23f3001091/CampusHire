import urllib.request
import json
import time
import os

base_url = "http://127.0.0.1:5000/api"

def make_request(url, data=None, headers=None, method="GET"):
    req_data = json.dumps(data).encode('utf-8') if data else None
    req_headers = headers or {}
    if data:
        req_headers["Content-Type"] = "application/json"
    
    req = urllib.request.Request(url, data=req_data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req) as res:
            return res.status, json.loads(res.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8')

print("--- Testing Jobs & Exports ---")

# 1. Login as Student
status, login_res = make_request(f"{base_url}/auth/login", data={
    "email": "student_yuvraj@placement.edu",
    "password": "password123"
}, method="POST")
assert status == 200, f"Student login failed: {login_res}"
student_token = login_res["data"]["access_token"]
student_headers = {"Authorization": f"Bearer {student_token}"}

# Trigger CSV Export
status, export_res = make_request(f"{base_url}/student/export-applications", headers=student_headers, method="POST")
print("Student CSV Trigger Status:", status)
print("Response:", export_res)
assert status == 202

# 2. Login as Company
status, login_res = make_request(f"{base_url}/auth/login", data={
    "email": "company@test.com",
    "password": "password123"
}, method="POST")
assert status == 200, f"Company login failed: {login_res}"
company_token = login_res["data"]["access_token"]
company_headers = {"Authorization": f"Bearer {company_token}"}

# Trigger CSV Export
status, c_export_res = make_request(f"{base_url}/company/export-placements", headers=company_headers, method="POST")
print("Company CSV Trigger Status:", status)
assert status == 202

# Trigger Analytics Report
status, report_res = make_request(f"{base_url}/company/generate-report", headers=company_headers, method="POST")
print("Company Report Trigger Status:", status)
assert status == 202

# 3. Login as Admin
status, login_res = make_request(f"{base_url}/auth/login", data={
    "email": "admin@placement.edu",
    "password": "password123"
}, method="POST")
assert status == 200, f"Admin login failed: {login_res}"
admin_token = login_res["data"]["access_token"]
admin_headers = {"Authorization": f"Bearer {admin_token}"}


# Trigger Interview Reminders
status, reminders_res = make_request(f"{base_url}/admin/trigger-reminders", headers=admin_headers, method="POST")
print("Admin Reminders Scan Status:", status)
print("Response:", reminders_res)
assert status == 200

# 4. Wait for Celery tasks to process
print("Waiting 6 seconds for background tasks...")
time.sleep(6)

# 5. Check Student Notifications
status, notif_res = make_request(f"{base_url}/notification/", headers=student_headers)
print("Student Notifications:")
found_export = False
found_reminder = False
for n in notif_res["data"]:
    print(f"- [{n['type']}] {n['title']}: {n['message']}")
    if "CSV Export Completed" in n['title']:
        found_export = True
        assert "download" in n['message']
    if "Upcoming Interview Reminder" in n['title']:
        found_reminder = True
        
assert found_export, "Student CSV export notification not found!"
assert found_reminder, "Student interview reminder notification not found!"

# 6. Check Company Notifications
status, notif_res = make_request(f"{base_url}/notification/", headers=company_headers)
print("Company Notifications:")
found_c_export = False
found_report = False
for n in notif_res["data"]:
    print(f"- [{n['type']}] {n['title']}: {n['message']}")
    if "Placement Export Completed" in n['title']:
        found_c_export = True
    if "Placement Analytics Report Ready" in n['title']:
        found_report = True
        
assert found_c_export, "Company CSV export notification not found!"
assert found_report, "Company monthly report notification not found!"

print("--- Verification Successful! ---")
