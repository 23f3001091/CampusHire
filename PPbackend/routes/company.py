from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from models import (
    Offer,
    db,
    User,
    CompanyProfile,
    PlacementDrive,
    Application,
    Interview,
    Offer
    )

from utils.decorators import company_required

company_bp = Blueprint("company", __name__)

# helper function to get the current company user
def get_logged_in_company():

    user_id = get_jwt_identity()

    user = db.session.get(
        User,
        user_id
    )

    if not user:
        return None

    return user.company_profile

# -------------------------------------------------------------
# Company Dashboard
# -------------------------------------------------------------
@company_bp.route("/dashboard", methods=["GET"])
@company_required
def company_dashboard():

    company = get_logged_in_company()

    total_drives = PlacementDrive.query.filter_by(
        company_id=company.id
    ).count()

    total_applications = (
        db.session.query(Application)
        .join(PlacementDrive)
        .filter(
            PlacementDrive.company_id == company.id
        )
        .count()
    )

    return jsonify({

        "success": True,

        "data": {

            "company_name": company.company_name,

            "approval_status": company.approval_status,

            "placement_drives": total_drives,

            "applications": total_applications

        }

    }), 200

# -------------------------------------------------------------
# Company Profile
# -------------------------------------------------------------
@company_bp.route("/profile", methods=["GET"])
@company_required
def get_company_profile():

    company = get_logged_in_company()

    return jsonify({

        "success": True,

        "data": {

            "company_name": company.company_name,

            "industry": company.industry,

            "website": company.website,

            "hr_name": company.hr_name,

            "hr_email": company.hr_email,

            "hr_phone": company.hr_phone,

            "description": company.description,

            "approval_status": company.approval_status

        }

    }), 200

# -------------------------------------------------------------
# Update Company Profile
# -------------------------------------------------------------
@company_bp.route("/profile", methods=["PUT"])
@company_required
def update_company_profile():

    company = get_logged_in_company()

    data = request.get_json()

    company.website = data.get(
        "website",
        company.website
    )

    company.hr_name = data.get(
        "hr_name",
        company.hr_name
    )

    company.hr_email = data.get(
        "hr_email",
        company.hr_email
    )

    company.hr_phone = data.get(
        "hr_phone",
        company.hr_phone
    )

    company.description = data.get(
        "description",
        company.description
    )

    company.updated_at = datetime.utcnow()

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Profile updated successfully."

    }), 200

# -------------------------------------------------------------
# Create Placement Drive
# -------------------------------------------------------------
@company_bp.route("/placement-drive", methods=["POST"])
@company_required
def create_placement_drive():

    company = get_logged_in_company()

    if company.approval_status != "approved":

        return jsonify({

            "success": False,

            "message": "Company is awaiting admin approval."

        }), 403

    data = request.get_json()

    drive = PlacementDrive(

        company_id=company.id,

        job_title=data["job_title"],

        job_type=data["job_type"],

        job_description=data["job_description"],

        ctc_lpa=data["ctc_lpa"],

        eligible_branches=data["eligible_branches"],

        min_cgpa=data["min_cgpa"],

        eligible_year=data["eligible_year"],

        max_backlogs=data["max_backlogs"],

        location=data["location"],

        application_deadline=datetime.strptime(

            data["application_deadline"],

            "%Y-%m-%d"

        ).date(),

        drive_date=datetime.strptime(

            data["drive_date"],

            "%Y-%m-%d"

        ).date(),

        status="draft"

    )

    db.session.add(drive)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Placement drive created successfully.",

        "drive_id": drive.id

    }), 201

# -------------------------------------------------------------
# My Placement Drives
# -------------------------------------------------------------
@company_bp.route("/placement-drives", methods=["GET"])
@company_required
def my_placement_drives():

    company = get_logged_in_company()

    drives = PlacementDrive.query.filter_by(

        company_id=company.id

    ).order_by(

        PlacementDrive.created_at.desc()

    ).all()

    data = []

    for drive in drives:

        data.append({

            "id": drive.id,

            "job_title": drive.job_title,

            "job_type": drive.job_type,

            "location": drive.location,

            "status": drive.status,

            "drive_date": drive.drive_date.isoformat(),

            "deadline": drive.application_deadline.isoformat(),

            "applications": len(drive.applications)

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Placement Drive Details
# -------------------------------------------------------------
@company_bp.route("/placement-drive/<string:drive_id>", methods=["GET"])
@company_required
def placement_drive_details(drive_id):

    company = get_logged_in_company()

    drive = PlacementDrive.query.filter_by(

        id=drive_id,

        company_id=company.id

    ).first()

    if not drive:

        return jsonify({

            "success": False,

            "message": "Placement drive not found."

        }), 404

    return jsonify({

        "success": True,

        "data": {

            "id": drive.id,

            "job_title": drive.job_title,

            "job_type": drive.job_type,

            "job_description": drive.job_description,

            "ctc_lpa": float(drive.ctc_lpa),

            "eligible_branches": drive.eligible_branches,

            "min_cgpa": float(drive.min_cgpa),

            "eligible_year": drive.eligible_year,

            "max_backlogs": drive.max_backlogs,

            "location": drive.location,

            "application_deadline": drive.application_deadline.isoformat(),

            "drive_date": drive.drive_date.isoformat(),

            "status": drive.status,

            "applications": len(drive.applications)

        }

    }), 200


# -------------------------------------------------------------
# Publish Placement Drive
# -------------------------------------------------------------
@company_bp.route("/placement-drive/<string:drive_id>/publish", methods=["PUT"])
@company_required
def publish_drive(drive_id):

    company = get_logged_in_company()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company.id
    ).first()

    if not drive:
        return jsonify({
            "success": False,
            "message": "Placement drive not found."
        }), 404

    if drive.status != "draft":
        return jsonify({
            "success": False,
            "message": "Only draft drives can be published."
        }), 400

    drive.status = "active"

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Placement drive published successfully."
    }), 200

# -------------------------------------------------------------
# Complete Placement Drive
# -------------------------------------------------------------
@company_bp.route("/placement-drive/<string:drive_id>/complete", methods=["PUT"])
@company_required
def complete_drive(drive_id):

    company = get_logged_in_company()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company.id
    ).first()

    if not drive:
        return jsonify({
            "success": False,
            "message": "Placement drive not found."
        }), 404

    drive.status = "completed"

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Placement drive marked as completed."
    }), 200

# -------------------------------------------------------------
# Cancel Placement Drive
# -------------------------------------------------------------
@company_bp.route("/placement-drive/<string:drive_id>/cancel", methods=["PUT"])
@company_required
def cancel_drive(drive_id):

    company = get_logged_in_company()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company.id
    ).first()

    if not drive:
        return jsonify({
            "success": False,
            "message": "Placement drive not found."
        }), 404

    drive.status = "cancelled"

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Placement drive cancelled."
    }), 200

# -------------------------------------------------------------
# Applications for Placement Drive
# -------------------------------------------------------------
@company_bp.route("/placement-drive/<string:drive_id>/applications", methods=["GET"])
@company_required
def drive_applications(drive_id):

    company = get_logged_in_company()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company.id
    ).first()

    if not drive:
        return jsonify({
            "success": False,
            "message": "Placement drive not found."
        }), 404

    data = []

    for app in drive.applications:

        student = app.student

        data.append({

            "application_id": app.id,

            "student_id": student.id,

            "student_name": student.full_name,

            "roll_number": student.roll_number,

            "branch": student.branch,

            "cgpa": float(student.cgpa),

            "status": app.status,

            "applied_at": app.applied_at.isoformat()

        })

    return jsonify({
        "success": True,
        "data": data
    }), 200

# -------------------------------------------------------------
# Update Application Status
# -------------------------------------------------------------
@company_bp.route("/application/<string:application_id>/status", methods=["PUT"])
@company_required
def update_application_status(application_id):

    company = get_logged_in_company()

    application = db.session.get(
        Application,
        application_id
    )

    if not application:
        return jsonify({
            "success": False,
            "message": "Application not found."
        }), 404

    if application.drive.company_id != company.id:
        return jsonify({
            "success": False,
            "message": "Unauthorized."
        }), 403

    body = request.get_json()

    application.status = body["status"]

    application.company_remarks = body.get("remarks")

    application.status_updated_at = datetime.utcnow()

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Application updated successfully."
    }), 200

