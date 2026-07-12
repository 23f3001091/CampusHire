import re
from decimal import Decimal, InvalidOperation
EMAIL_REGEX = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

# -------------------------------------------Authentication Validators---------------------------------------------------------------
def validate_email(email):
    if not email:
        return False, "Email is required."

    if not re.match(EMAIL_REGEX, email):
        return False, "Invalid email format."

    return True, ""


def validate_password(password):
    if not password:
        return False, "Password is required."

    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    return True, ""


def validate_role(role):
    allowed_roles = ["student", "company"]

    if role not in allowed_roles:
        return False, "Role must be either 'student' or 'company'."

    return True, ""


#----------------------------------------------------------------- Generic Validator-------------------------------------------------------------

def validate_required_fields(data, fields):
    """
    Ensures all required fields exist and are not empty.
    """

    if not data or not isinstance(data, dict):
        return None, "Request body must be a valid JSON object."

    for field in fields:

        value = data.get(field)

        if value is None:
            return None, f"{field} is required."

        if isinstance(value, str) and value.strip() == "":
            return None, f"{field} is required."

    return data, None

#------------------------------------------------------- Role Profile Validators---------------------------------------------------

def validate_student_profile(data):
    required_fields = ["full_name", "roll_number", "branch", "department", "current_year", "cgpa"]
    _, error = validate_required_fields(data, required_fields)
    if error:
        return None, error

    try:
        current_year = int(data["current_year"])
    except (TypeError, ValueError):
        return None, "Current year must be an integer."

    try:
        cgpa = Decimal(str(data["cgpa"]))
    except (InvalidOperation, TypeError):
        return None, "CGPA must be a valid decimal number."

    if not 1 <= current_year <= 4:
        return None, "Current year must be between 1 and 4."

    if not Decimal("0.00") <= cgpa <= Decimal("10.00"):
        return None, "CGPA must be between 0.00 and 10.00."

    validated_data = {
        "full_name": data["full_name"].strip(),
        "roll_number": data["roll_number"].strip().upper(),
        "branch": data["branch"].strip(),
        "department": data["department"].strip(),
        "current_year": current_year,
        "cgpa": cgpa
    }
    return validated_data, None

def validate_company_profile(data):
    required_fields = ["company_name", "industry", "hr_name", "hr_email", "hr_phone"]
    _, error = validate_required_fields(data, required_fields)
    if error:
        return None, error

    email_ok, email_error = validate_email(data["hr_email"])
    if not email_ok:
        return None, email_error

    validated_data = {
        "company_name": data["company_name"].strip(),
        "industry": data["industry"].strip(),
        "website": data.get("website", "").strip(),
        "hr_name": data["hr_name"].strip(),
        "hr_email": data["hr_email"].strip().lower(),
        "hr_phone": data["hr_phone"].strip(),
        "description": data.get("description", "").strip()
    }
    return validated_data, None