import urllib.request
import json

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

# Login as admin
status, login_data = make_request(f"{base_url}/auth/login", data={
    "email": "admin@placement.edu",
    "password": "admin123"
}, method="POST")

print("Login Status:", status)
token = login_data["data"]["access_token"]
headers = {
    "Authorization": f"Bearer {token}"
}

# Fetch student list
status, students_data = make_request(f"{base_url}/admin/students", headers=headers)
print("Students List Status:", status)
students = students_data["data"]
if students:
    s_id = students[0]["id"]
    print(f"Testing student details for ID: {s_id}")
    status, student_res = make_request(f"{base_url}/admin/student/{s_id}", headers=headers)
    print("Student Details Status:", status)
    print("Student Details Response:", student_res)

# Fetch companies list
status, companies_data = make_request(f"{base_url}/admin/companies", headers=headers)
print("Companies List Status:", status)
companies = companies_data["data"]
if companies:
    c_id = companies[0]["id"]
    print(f"Testing company details for ID: {c_id}")
    status, company_res = make_request(f"{base_url}/admin/company/{c_id}", headers=headers)
    print("Company Details Status:", status)
    print("Company Details Response:", company_res)
