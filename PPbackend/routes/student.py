from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from models import (
    db,
    User,
    StudentProfile,
    CompanyProfile,
    PlacementDrive,
    Application,
    Offer,
    Interview
)

from utils.decorators import student_required
from utils.cache import cache_response, invalidate_cache

student_bp = Blueprint("student", __name__)


def get_logged_in_student():

    user_id = get_jwt_identity()

    user = db.session.get(
        User,
        user_id
    )

    if not user:
        return None

    return user.student_profile

# -------------------------------------------------------------
# Student Dashboard
# -------------------------------------------------------------
@student_bp.route("/dashboard", methods=["GET"])
@student_required
def student_dashboard():

    student = get_logged_in_student()

    all_drives = PlacementDrive.query.filter_by(
        status="active"
    ).all()

    total_applications = Application.query.filter_by(
        student_id=student.id
    ).count()

    # Fetch all interviews for this student
    interviews = Interview.query.join(Application).filter(Application.student_id == student.id).order_by(Interview.scheduled_at.desc()).all()
    
    interviews_data = []
    for iv in interviews:
        interviews_data.append({
            "id": iv.id,
            "company": iv.application.drive.company.company_name,
            "job_title": iv.application.drive.job_title,
            "round_number": iv.round_number,
            "round_name": iv.round_name,
            "scheduled_at": iv.scheduled_at.isoformat(),
            "mode": iv.mode,
            "location_or_link": iv.location_or_link,
            "result": iv.result
        })

    return jsonify({

        "success": True,

        "data": {

            "student_name": student.full_name,

            "placement_status": student.placement_status,

            "available_drives": len(all_drives),

            "applications": total_applications,

            "interviews": interviews_data

        }

    }), 200

# get student profile
@student_bp.route("/profile", methods=["GET"])
@student_required
@cache_response(timeout=300, key_prefix="student_profile")
def student_profile():

    student = get_logged_in_student()

    return jsonify({

        "success": True,

        "data": {

            "full_name": student.full_name,

            "roll_number": student.roll_number,

            "branch": student.branch,

            "department": student.department,

            "current_year": student.current_year,

            "cgpa": float(student.cgpa),

            "skills": student.skills,

            "certifications": student.certifications,

            "linkedin_url": student.linkedin_url,

            "github_url": student.github_url,

            "resume_url": student.resume_url,

            "phone": student.phone,

            "placement_status": student.placement_status

        }

    }), 200

#update student profile
@student_bp.route("/profile", methods=["PUT"])
@student_required
def update_student_profile():

    student = get_logged_in_student()

    data = request.get_json()

    if "full_name" in data:
        student.full_name = data["full_name"].strip()
    
    if "roll_number" in data:
        roll = data["roll_number"].strip().upper()
        other = StudentProfile.query.filter(StudentProfile.roll_number == roll, StudentProfile.id != student.id).first()
        if other:
            return jsonify({"success": False, "message": "Roll number already exists."}), 409
        student.roll_number = roll

    if "branch" in data:
        student.branch = data["branch"].strip()

    if "department" in data:
        student.department = data["department"].strip()

    if "current_year" in data:
        try:
            cy = int(data["current_year"])
            if not 1 <= cy <= 6:
                raise ValueError()
            student.current_year = cy
        except (ValueError, TypeError):
            return jsonify({"success": False, "message": "Current academic year must be between 1 and 6."}), 400

    if "cgpa" in data:
        try:
            cg = Decimal(str(data["cgpa"]))
            if not Decimal("0.00") <= cg <= Decimal("10.00"):
                raise ValueError()
            student.cgpa = cg
        except (ValueError, TypeError, InvalidOperation):
            return jsonify({"success": False, "message": "CGPA must be a valid decimal number between 0.00 and 10.00."}), 400

    student.phone = data.get(
        "phone",
        student.phone
    )

    student.skills = data.get(
        "skills",
        student.skills
    )

    student.certifications = data.get(
        "certifications",
        student.certifications
    )

    student.linkedin_url = data.get(
        "linkedin_url",
        student.linkedin_url
    )

    student.github_url = data.get(
        "github_url",
        student.github_url
    )

    student.resume_url = data.get(
        "resume_url",
        student.resume_url
    )

    db.session.commit()
    invalidate_cache("students")
    invalidate_cache("student_profile")

    return jsonify({

        "success": True,

        "message": "Profile updated."

    }), 200

#View Active Placement Drives
@student_bp.route("/placement-drives", methods=["GET"])
@student_required
@cache_response(timeout=300, key_prefix="drives")
def available_drives():

    student = get_logged_in_student()

    drives = PlacementDrive.query.filter_by(
        status="active"
    ).all()

    data = []

    for drive in drives:

        is_eligible = (
            student.cgpa >= drive.min_cgpa and
            drive.is_student_eligible_year(student.current_year) and
            student.branch in drive.eligible_branches
        )

        has_applied = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive.id
        ).first() is not None

        data.append({

            "id": drive.id,

            "company": drive.company.company_name,

            "company_id": drive.company.id,

            "job_title": drive.job_title,

            "job_type": drive.job_type,

            "ctc_lpa": float(drive.ctc_lpa),

            "location": drive.location,

            "deadline": drive.application_deadline.isoformat(),

            "drive_date": drive.drive_date.isoformat(),

            "has_applied": has_applied,

            "is_eligible": is_eligible

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

#Drive Details
@student_bp.route("/placement-drive/<string:drive_id>", methods=["GET"])
@student_required
def drive_details(drive_id):

    drive = db.session.get(
        PlacementDrive,
        drive_id
    )

    if not drive or drive.status != "active":

        return jsonify({

            "success": False,

            "message": "Placement drive not found."

        }), 404

    student = get_logged_in_student()
    has_applied = Application.query.filter_by(
        student_id=student.id,
        drive_id=drive.id
    ).first() is not None

    return jsonify({

        "success": True,

        "data": {

            "id": drive.id,

            "company": drive.company.company_name,

            "company_id": drive.company.id,

            "job_title": drive.job_title,

            "job_description": drive.job_description,

            "job_type": drive.job_type,

            "ctc_lpa": float(drive.ctc_lpa),

            "eligible_branches": drive.eligible_branches,

            "min_cgpa": float(drive.min_cgpa),

            "eligible_year": drive.eligible_year,

            "location": drive.location,

            "deadline": drive.application_deadline.isoformat(),

            "drive_date": drive.drive_date.isoformat(),

            "has_applied": has_applied

        }

    }), 200

#Apply to Placement Drive

@student_bp.route("/placement-drive/<string:drive_id>/apply", methods=["POST"])
@student_required
def apply_drive(drive_id):

    student = get_logged_in_student()

    drive = db.session.get(
        PlacementDrive,
        drive_id
    )

    if not drive:

        return jsonify({

            "success": False,

            "message": "Placement drive not found."

        }), 404

    if drive.status != "active":

        return jsonify({

            "success": False,

            "message": "Applications are closed."

        }), 400

    existing = Application.query.filter_by(

        student_id=student.id,

        drive_id=drive.id

    ).first()

    if existing:

        return jsonify({

            "success": False,

            "message": "Already applied."

        }), 409

    if student.cgpa < drive.min_cgpa:

        return jsonify({

            "success": False,

            "message": "CGPA criteria not satisfied."

        }), 400

    if not drive.is_student_eligible_year(student.current_year):

        return jsonify({

            "success": False,

            "message": "Year criteria not satisfied."

        }), 400

    if student.branch not in drive.eligible_branches:

        return jsonify({

            "success": False,

            "message": "Branch not eligible."

        }), 400

    application = Application(

        student_id=student.id,

        drive_id=drive.id,

        status="applied"

    )

    db.session.add(application)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Application submitted successfully."

    }), 201

# -------------------------------------------------------------
# My Applications
# -------------------------------------------------------------
@student_bp.route("/applications", methods=["GET"])
@student_required
def my_applications():

    student = get_logged_in_student()

    applications = Application.query.filter_by(
        student_id=student.id
    ).order_by(
        Application.applied_at.desc()
    ).all()

    data = []

    for app in applications:

        drive = app.drive

        data.append({

            "application_id": app.id,

            "drive_id": drive.id,

            "company": drive.company.company_name,

            "job_title": drive.job_title,

            "status": app.status,

            "applied_at": app.applied_at.isoformat(),

            "drive_date": drive.drive_date.isoformat()

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Application Details
# -------------------------------------------------------------
@student_bp.route("/application/<string:application_id>", methods=["GET"])
@student_required
def application_details(application_id):

    student = get_logged_in_student()

    application = Application.query.filter_by(

        id=application_id,

        student_id=student.id

    ).first()

    if not application:

        return jsonify({

            "success": False,

            "message": "Application not found."

        }), 404

    drive = application.drive

    return jsonify({

        "success": True,

        "data": {

            "application_id": application.id,

            "company": drive.company.company_name,

            "job_title": drive.job_title,

            "status": application.status,

            "student_remarks": application.student_remarks,

            "company_remarks": application.company_remarks,

            "rejection_reason": application.rejection_reason,

            "applied_at": application.applied_at.isoformat(),

            "status_updated_at": application.status_updated_at.isoformat(),

            "interviews": [{
                "id": i.id,
                "round_number": i.round_number,
                "round_name": i.round_name,
                "scheduled_at": i.scheduled_at.isoformat(),
                "mode": i.mode,
                "location_or_link": i.location_or_link,
                "result": i.result
            } for i in application.interviews]

        }

    }), 200

# -------------------------------------------------------------
# Withdraw Application
# -------------------------------------------------------------
@student_bp.route("/application/<string:application_id>/withdraw", methods=["DELETE"])
@student_required
def withdraw_application(application_id):

    student = get_logged_in_student()

    application = Application.query.filter_by(

        id=application_id,

        student_id=student.id

    ).first()

    if not application:

        return jsonify({

            "success": False,

            "message": "Application not found."

        }), 404

    if application.status != "applied":

        return jsonify({

            "success": False,

            "message": "Application can no longer be withdrawn."

        }), 400

    db.session.delete(application)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Application withdrawn successfully."

    }), 200

# -------------------------------------------------------------
# Placement History
# -------------------------------------------------------------
@student_bp.route("/placement-history", methods=["GET"])
@student_required
def placement_history():

    student = get_logged_in_student()

    offers = Offer.query.filter_by(
        student_id=student.id
    ).all()

    data = []

    for offer in offers:

        drive = offer.drive

        data.append({

            "offer_id": offer.id,

            "company": drive.company.company_name,

            "designation": offer.designation,

            "ctc_lpa": float(offer.ctc_lpa),

            "location": offer.location,

            "joining_date": (
                offer.joining_date.isoformat()
                if offer.joining_date
                else None
            ),

            "status": offer.status,

            "issued_at": offer.issued_at.isoformat()

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Update Offer Status (Accept / Decline)
# -------------------------------------------------------------
@student_bp.route("/offer/<string:offer_id>/status", methods=["PUT"])
@student_required
def update_offer_status(offer_id):

    student = get_logged_in_student()

    offer = db.session.get(
        Offer,
        offer_id
    )

    if not offer or offer.student_id != student.id:

        return jsonify({

            "success": False,

            "message": "Offer not found."

        }), 404

    body = request.get_json(silent=True) or {}
    status = body.get("status")

    if status not in ["accepted", "declined"]:

        return jsonify({

            "success": False,

            "message": "Invalid offer status response."

        }), 400

    offer.status = status
    offer.responded_at = datetime.utcnow()

    if status == "accepted":
        student.placement_status = "placed"
    elif status == "declined":
        # Check if there are any other accepted offers
        other_accepted = Offer.query.filter_by(
            student_id=student.id,
            status="accepted"
        ).first()

        if not other_accepted:
            student.placement_status = "open"

    db.session.commit()

    return jsonify({

        "success": True,

        "message": f"Offer {status} successfully."

    }), 200


# -------------------------------------------------------------
# Approved Companies list for Students
# -------------------------------------------------------------
@student_bp.route("/companies", methods=["GET"])
@student_required
@cache_response(timeout=600, key_prefix="companies")
def get_approved_companies():
    companies = CompanyProfile.query.filter_by(approval_status="approved").all()
    data = []
    for company in companies:
        data.append({
            "id": company.id,
            "company_name": company.company_name,
            "industry": company.industry,
            "website": company.website,
            "description": company.description
        })
    return jsonify({
        "success": True,
        "data": data
    }), 200


# -------------------------------------------------------------
# Company details for Students (includes its active drives)
# -------------------------------------------------------------
@student_bp.route("/company/<string:company_id>", methods=["GET"])
@student_required
def get_company_details(company_id):
    company = db.session.get(CompanyProfile, company_id)
    if not company or company.approval_status != "approved":
        return jsonify({
            "success": False,
            "message": "Company not found."
        }), 404

    student = get_logged_in_student()

    # Get active drives for this company
    drives = PlacementDrive.query.filter_by(company_id=company_id, status="active").all()
    drives_data = []
    for drive in drives:
        is_eligible = (
            student.cgpa >= drive.min_cgpa and
            drive.is_student_eligible_year(student.current_year) and
            student.branch in drive.eligible_branches
        )
        has_applied = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive.id
        ).first() is not None

        drives_data.append({
            "id": drive.id,
            "job_title": drive.job_title,
            "job_type": drive.job_type,
            "ctc_lpa": float(drive.ctc_lpa),
            "location": drive.location,
            "deadline": drive.application_deadline.isoformat(),
            "is_eligible": is_eligible,
            "has_applied": has_applied
        })

    return jsonify({
        "success": True,
        "data": {
            "id": company.id,
            "company_name": company.company_name,
            "industry": company.industry,
            "website": company.website,
            "description": company.description,
            "hr_name": company.hr_name,
            "hr_email": company.hr_email,
            "drives": drives_data
        }
    }), 200

# -------------------------------------------------------------
# Trigger CSV Export (Async)
# -------------------------------------------------------------
@student_bp.route("/export-applications", methods=["POST"])
@student_required
def export_student_apps():
    student = get_logged_in_student()
    if not student:
        return jsonify({
            "success": False,
            "message": "Student profile not found."
        }), 404

    from tasks import export_student_applications
    # Trigger Celery Task asynchronously
    export_student_applications.delay(student.id, student.user.id)

    return jsonify({
        "success": True,
        "message": "CSV export job initiated. You will receive a notification when the download link is ready!"
    }), 202



