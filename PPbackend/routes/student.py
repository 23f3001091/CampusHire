from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from models import (
    db,
    User,
    StudentProfile,
    CompanyProfile,
    PlacementDrive,
    Application,
    Offer
)

from utils.decorators import student_required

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

    available_drives = PlacementDrive.query.filter_by(
        status="active"
    ).count()

    total_applications = Application.query.filter_by(
        student_id=student.id
    ).count()

    return jsonify({

        "success": True,

        "data": {

            "student_name": student.full_name,

            "placement_status": student.placement_status,

            "available_drives": available_drives,

            "applications": total_applications

        }

    }), 200

# get student profile
@student_bp.route("/profile", methods=["GET"])
@student_required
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

    return jsonify({

        "success": True,

        "message": "Profile updated."

    }), 200

#View Active Placement Drives
@student_bp.route("/placement-drives", methods=["GET"])
@student_required
def available_drives():

    student = get_logged_in_student()

    drives = PlacementDrive.query.filter_by(
        status="active"
    ).all()

    data = []

    for drive in drives:

        if student.cgpa < drive.min_cgpa:
            continue

        if student.current_year != drive.eligible_year:
            continue

        if student.branch not in drive.eligible_branches:
            continue

        data.append({

            "id": drive.id,

            "company": drive.company.company_name,

            "job_title": drive.job_title,

            "job_type": drive.job_type,

            "ctc_lpa": float(drive.ctc_lpa),

            "location": drive.location,

            "deadline": drive.application_deadline.isoformat(),

            "drive_date": drive.drive_date.isoformat()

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

    return jsonify({

        "success": True,

        "data": {

            "company": drive.company.company_name,

            "job_title": drive.job_title,

            "job_description": drive.job_description,

            "job_type": drive.job_type,

            "ctc_lpa": float(drive.ctc_lpa),

            "eligible_branches": drive.eligible_branches,

            "min_cgpa": float(drive.min_cgpa),

            "eligible_year": drive.eligible_year,

            "location": drive.location,

            "deadline": drive.application_deadline.isoformat(),

            "drive_date": drive.drive_date.isoformat()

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

    if student.current_year != drive.eligible_year:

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

            "status_updated_at": application.status_updated_at.isoformat()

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

