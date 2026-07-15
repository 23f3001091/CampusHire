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
    Offer,
    Notification
    )

from utils.decorators import company_required
from utils.cache import cache_response, invalidate_cache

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
    invalidate_cache("companies")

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
    invalidate_cache("drives")
    invalidate_cache("company_drives")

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
@cache_response(timeout=300, key_prefix="company_drives")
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
# Update Placement Drive (Only if status is draft)
# -------------------------------------------------------------
@company_bp.route("/placement-drive/<string:drive_id>", methods=["PUT"])
@company_required
def update_placement_drive(drive_id):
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
            "message": "Only draft drives can be edited."
        }), 400

    data = request.get_json()

    if "job_title" in data:
        drive.job_title = data["job_title"]
    if "job_type" in data:
        drive.job_type = data["job_type"]
    if "job_description" in data:
        drive.job_description = data["job_description"]
    if "ctc_lpa" in data:
        drive.ctc_lpa = data["ctc_lpa"]
    if "eligible_branches" in data:
        drive.eligible_branches = data["eligible_branches"]
    if "min_cgpa" in data:
        drive.min_cgpa = data["min_cgpa"]
    if "eligible_year" in data:
        drive.eligible_year = data["eligible_year"]
    if "max_backlogs" in data:
        drive.max_backlogs = data["max_backlogs"]
    if "location" in data:
        drive.location = data["location"]
    if "application_deadline" in data:
        drive.application_deadline = datetime.strptime(
            data["application_deadline"],
            "%Y-%m-%d"
        ).date()
    if "drive_date" in data:
        drive.drive_date = datetime.strptime(
            data["drive_date"],
            "%Y-%m-%d"
        ).date()

    db.session.commit()
    invalidate_cache("drives")
    invalidate_cache("company_drives")

    return jsonify({
        "success": True,
        "message": "Placement drive updated successfully."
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
    invalidate_cache("drives")
    invalidate_cache("company_drives")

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
    invalidate_cache("drives")
    invalidate_cache("company_drives")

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
    invalidate_cache("drives")
    invalidate_cache("company_drives")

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
# View Application details (including Student Profile)
# -------------------------------------------------------------
@company_bp.route("/application/<string:application_id>", methods=["GET"])
@company_required
def get_application_details(application_id):
    company = get_logged_in_company()
    application = db.session.get(Application, application_id)
    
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

    student = application.student
    return jsonify({
        "success": True,
        "data": {
            "application_id": application.id,
            "status": application.status,
            "applied_at": application.applied_at.isoformat(),
            "company_remarks": application.company_remarks,
            "student_remarks": application.student_remarks,
            "rejection_reason": application.rejection_reason,
            "job_title": application.drive.job_title,
            "drive_id": application.drive.id,
            
            "student": {
                "id": student.id,
                "full_name": student.full_name,
                "roll_number": student.roll_number,
                "branch": student.branch,
                "department": student.department,
                "current_year": student.current_year,
                "cgpa": float(student.cgpa),
                "resume_url": student.resume_url,
                "skills": student.skills,
                "certifications": student.certifications,
                "linkedin_url": student.linkedin_url,
                "github_url": student.github_url,
                "phone": student.phone,
                "placement_status": student.placement_status
            }
        }
    }), 200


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

    if application.status in ["interviewing", "selected", "rejected"] and body["status"] in ["shortlisted", "applied"]:
        return jsonify({
            "success": False,
            "message": f"Cannot revert application status to {body['status']} once interview process has proceeded."
        }), 400

    application.status = body["status"]

    application.company_remarks = body.get("remarks")

    application.status_updated_at = datetime.utcnow()

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Application updated successfully."
    }), 200

# -------------------------------------------------------------
# Schedule Interview
# -------------------------------------------------------------
@company_bp.route("/application/<string:application_id>/interview", methods=["POST"])
@company_required
def schedule_interview(application_id):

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

    interview = Interview(

        application_id=application.id,

        round_number=body["round_number"],

        round_name=body["round_name"],

        scheduled_at=datetime.strptime(
            body["scheduled_at"],
            "%Y-%m-%d %H:%M"
        ),

        mode=body["mode"],

        location_or_link=body["location_or_link"]

    )

    application.status = "interviewing"

    db.session.add(interview)

    notification = Notification(

        user_id=application.student.user_id,

        title="Interview Scheduled",

        message=f"Interview scheduled for {application.drive.job_title}",

        type="application",

        ref_id=application.id

    )

    db.session.add(notification)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Interview scheduled successfully."

    }), 201

# -------------------------------------------------------------
# View Interviews
# -------------------------------------------------------------
@company_bp.route("/application/<string:application_id>/interviews", methods=["GET"])
@company_required
def get_interviews(application_id):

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

    data = []

    for interview in application.interviews:

        data.append({

            "id": interview.id,

            "round_number": interview.round_number,

            "round_name": interview.round_name,

            "scheduled_at": interview.scheduled_at.isoformat(),

            "mode": interview.mode,

            "location_or_link": interview.location_or_link,

            "result": interview.result

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Update Interview Result
# -------------------------------------------------------------
@company_bp.route("/interview/<string:interview_id>", methods=["PUT"])
@company_required
def update_interview(interview_id):

    interview = db.session.get(
        Interview,
        interview_id
    )

    if not interview:

        return jsonify({

            "success": False,

            "message": "Interview not found."

        }), 404

    body = request.get_json()

    interview.result = body["result"]

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Interview updated."

    }), 200

# -------------------------------------------------------------
# Delete Interview
# -------------------------------------------------------------
@company_bp.route("/interview/<string:interview_id>", methods=["DELETE"])
@company_required
def delete_interview(interview_id):

    interview = db.session.get(
        Interview,
        interview_id
    )

    if not interview:

        return jsonify({

            "success": False,

            "message": "Interview not found."

        }), 404

    db.session.delete(interview)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Interview deleted."

    }), 200

# -------------------------------------------------------------
# Issue Offer
# -------------------------------------------------------------
@company_bp.route("/application/<string:application_id>/offer", methods=["POST"])
@company_required
def issue_offer(application_id):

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

    if application.offer:

        return jsonify({
            "success": False,
            "message": "Offer already exists."
        }), 409

    body = request.get_json()

    offer = Offer(

        application_id=application.id,

        drive_id=application.drive.id,

        student_id=application.student.id,

        ctc_lpa=body["ctc_lpa"],

        designation=body["designation"],

        location=body["location"],

        joining_date=datetime.strptime(
            body["joining_date"],
            "%Y-%m-%d"
        ).date()

    )

    if application.status != "selected":
        return jsonify({
            "success": False,
            "message": "Application must be marked as selected before issuing an offer."
        }), 400

    application.student.placement_status = "placed"

    db.session.add(offer)

    notification = Notification(

        user_id=application.student.user_id,

        title="Offer Received",

        message=f"You have received an offer from {company.company_name}",

        type="offer",

        ref_id=offer.id

    )

    db.session.add(notification)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Offer issued successfully.",

        "offer_id": offer.id

    }), 201

# -------------------------------------------------------------
# Company Offers
# -------------------------------------------------------------
@company_bp.route("/offers", methods=["GET"])
@company_required
def company_offers():

    company = get_logged_in_company()

    offers = Offer.query.join(
        PlacementDrive
    ).filter(

        PlacementDrive.company_id == company.id

    ).all()

    data = []

    for offer in offers:

        data.append({

            "offer_id": offer.id,

            "student_name": offer.student.full_name,

            "job_title": offer.drive.job_title,

            "designation": offer.designation,

            "ctc_lpa": float(offer.ctc_lpa),

            "status": offer.status,

            "issued_at": offer.issued_at.isoformat()

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Offer Details
# -------------------------------------------------------------
@company_bp.route("/offer/<string:offer_id>", methods=["GET"])
@company_required
def offer_details(offer_id):

    company = get_logged_in_company()

    offer = db.session.get(
        Offer,
        offer_id
    )

    if not offer:

        return jsonify({

            "success": False,

            "message": "Offer not found."

        }), 404

    if offer.drive.company_id != company.id:

        return jsonify({

            "success": False,

            "message": "Unauthorized."

        }), 403

    return jsonify({

        "success": True,

        "data": {

            "student_name": offer.student.full_name,

            "company": offer.drive.company.company_name,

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

        }

    }), 200

# -------------------------------------------------------------
# Revoke Offer
# -------------------------------------------------------------
@company_bp.route("/offer/<string:offer_id>/revoke", methods=["PUT"])
@company_required
def revoke_offer(offer_id):

    company = get_logged_in_company()

    offer = db.session.get(
        Offer,
        offer_id
    )

    if not offer:

        return jsonify({

            "success": False,

            "message": "Offer not found."

        }), 404

    if offer.drive.company_id != company.id:

        return jsonify({

            "success": False,

            "message": "Unauthorized."

        }), 403

    offer.status = "revoked"

    notification = Notification(

        user_id=offer.student.user_id,

        title="Offer Revoked",

        message=f"Your offer from {company.company_name} has been revoked.",

        type="offer",

        ref_id=offer.id

    )

    db.session.add(notification)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Offer revoked successfully."

    }), 200

# -------------------------------------------------------------
# Trigger Placements CSV Export (Async)
# -------------------------------------------------------------
@company_bp.route("/export-placements", methods=["POST"])
@company_required
def export_placements_csv():
    company = get_logged_in_company()
    if not company:
        return jsonify({
            "success": False,
            "message": "Company profile not found."
        }), 404

    from tasks import export_company_placements
    # Trigger Celery Task
    export_company_placements.delay(company.id, company.user_id)

    return jsonify({
        "success": True,
        "message": "Placements export job initiated. You will receive a notification when the download link is ready!"
    }), 202


# -------------------------------------------------------------
# Trigger Placement Report Generation (Async)
# -------------------------------------------------------------
@company_bp.route("/generate-report", methods=["POST"])
@company_required
def generate_placement_report():
    company = get_logged_in_company()
    if not company:
        return jsonify({
            "success": False,
            "message": "Company profile not found."
        }), 404

    from tasks import generate_monthly_report
    # Trigger Celery Task
    generate_monthly_report.delay(company.id, company.user_id)

    return jsonify({
        "success": True,
        "message": "Placement analytics report generation initiated. You will receive a notification when it is ready!"
    }), 202


