from datetime import datetime

from flask import Blueprint, jsonify, request

from models import (
    db,
    User,
    CompanyProfile,
    StudentProfile,
    PlacementDrive,
    Application,
    Offer
)

from utils.decorators import admin_required
admin_bp = Blueprint("admin", __name__)

# -------------------------------------------------------------
# Admin Dashboard
# -------------------------------------------------------------
@admin_bp.route("/dashboard", methods=["GET"])
@admin_required
def admin_dashboard():

    total_students = StudentProfile.query.count()

    total_companies = CompanyProfile.query.count()

    total_drives = PlacementDrive.query.count()

    total_applications = Application.query.count()

    return jsonify({

        "success": True,

        "data": {

            "students": total_students,

            "companies": total_companies,

            "placement_drives": total_drives,

            "applications": total_applications

        }

    }), 200

# -------------------------------------------------------------
# Get All Companies
# -------------------------------------------------------------
@admin_bp.route("/companies", methods=["GET"])
@admin_required
def get_all_companies():

    companies = CompanyProfile.query.order_by(
        CompanyProfile.created_at.desc()
    ).all()

    data = []

    for company in companies:

        data.append({

            "id": company.id,

            "company_name": company.company_name,

            "industry": company.industry,

            "website": company.website,

            "hr_name": company.hr_name,

            "hr_email": company.hr_email,

            "approval_status": company.approval_status,

            "created_at": company.created_at.isoformat(),

            "is_active": company.user.is_active,

            "is_blacklisted": company.user.is_blacklisted

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Company Details
# -------------------------------------------------------------
@admin_bp.route("/company/<string:company_id>", methods=["GET"])
@admin_required
def get_company(company_id):

    company = db.session.get(
        CompanyProfile,
        company_id
    )

    if not company:

        return jsonify({

            "success": False,

            "message": "Company not found."

        }), 404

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

            "hr_phone": company.hr_phone,

            "approval_status": company.approval_status,

            "approved_at": company.approved_at.isoformat() if company.approved_at else None,

            "created_at": company.created_at.isoformat(),

            "is_active": company.user.is_active,

            "is_blacklisted": company.user.is_blacklisted

        }

    }), 200

# -------------------------------------------------------------
# Search Companies
# -------------------------------------------------------------
@admin_bp.route("/companies/search", methods=["GET"])
@admin_required
def search_companies():

    query = request.args.get("q", "").strip()

    companies = CompanyProfile.query.filter(

        db.or_(

            CompanyProfile.company_name.ilike(f"%{query}%"),

            CompanyProfile.industry.ilike(f"%{query}%")

        )

    ).all()

    results = []

    for company in companies:

        results.append({

            "id": company.id,

            "company_name": company.company_name,

            "industry": company.industry,

            "approval_status": company.approval_status,

            "is_active": company.user.is_active,

            "is_blacklisted": company.user.is_blacklisted

        })

    return jsonify({

        "success": True,

        "data": results

    }), 200

# -------------------------------------------------------------
# Activate Company
# -------------------------------------------------------------
@admin_bp.route("/company/<string:company_id>/activate", methods=["PUT"])
@admin_required
def activate_company(company_id):

    company = db.session.get(
        CompanyProfile,
        company_id
    )

    if not company:

        return jsonify({

            "success": False,

            "message": "Company not found."

        }), 404

    company.user.is_active = True

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Company activated successfully."

    }), 200

# -------------------------------------------------------------
# Deactivate Company
# -------------------------------------------------------------
@admin_bp.route("/company/<string:company_id>/deactivate", methods=["PUT"])
@admin_required
def deactivate_company(company_id):

    company = db.session.get(
        CompanyProfile,
        company_id
    )

    if not company:

        return jsonify({

            "success": False,

            "message": "Company not found."

        }), 404

    company.user.is_active = False

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Company deactivated successfully."

    }), 200

# -------------------------------------------------------------
# Blacklist Company
# -------------------------------------------------------------
@admin_bp.route("/company/<string:company_id>/blacklist", methods=["PUT"])
@admin_required
def blacklist_company(company_id):

    company = db.session.get(
        CompanyProfile,
        company_id
    )

    if not company:

        return jsonify({

            "success": False,

            "message": "Company not found."

        }), 404

    body = request.get_json(silent=True) or {}

    company.user.is_blacklisted = True

    company.user.blacklist_reason = body.get("reason")

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Company blacklisted successfully."

    }), 200

# -------------------------------------------------------------
# Remove Company (Soft Delete)
# -------------------------------------------------------------
@admin_bp.route("/company/<string:company_id>", methods=["DELETE"])
@admin_required
def delete_company(company_id):

    company = db.session.get(
        CompanyProfile,
        company_id
    )

    if not company:

        return jsonify({

            "success": False,

            "message": "Company not found."

        }), 404

    company.user.is_active = False

    company.user.is_blacklisted = True

    company.user.blacklist_reason = "Removed by admin"

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Company removed successfully."

    }), 200

#-------------------------------------------------------------Pending Companies Route---------------------------------------------------------------
@admin_bp.route("/companies/pending", methods=["GET"])
@admin_required
def get_pending_companies():

    companies = CompanyProfile.query.filter_by(
        approval_status="pending"
    ).all()

    data = []

    for company in companies:

        data.append({

            "id": company.id,

            "company_name": company.company_name,

            "industry": company.industry,

            "hr_name": company.hr_name,

            "hr_email": company.hr_email,

            "created_at": company.created_at.isoformat()

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

#-------------------------------------------------------------Approve Company Route---------------------------------------------------------------

@admin_bp.route("/company/<string:company_id>/approve", methods=["PUT"])
@admin_required
def approve_company(company_id):

    company = db.session.get(
        CompanyProfile,
        company_id
    )

    if not company:

        return jsonify({
            "success": False,
            "message": "Company not found."
        }), 404

    if company.approval_status == "approved":

        return jsonify({
            "success": False,
            "message": "Company already approved."
        }), 409

    company.approval_status = "approved"
    company.approved_at = datetime.utcnow()
    company.rejection_reason = None

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Company approved successfully."

    }), 200

#-------------------------------------------------------------Reject Company Route---------------------------------------------------------------

@admin_bp.route("/company/<string:company_id>/reject", methods=["PUT"])
@admin_required
def reject_company(company_id):

    company = db.session.get(
        CompanyProfile,
        company_id
    )

    if not company:

        return jsonify({
            "success": False,
            "message": "Company not found."
        }), 404

    data = request.get_json(silent=True)

    reason = ""

    if data:
        reason = data.get("reason", "").strip()

    company.approval_status = "rejected"
    company.rejection_reason = reason
    company.approved_at = None

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Company rejected."

    }), 200


# -------------------------------------------------------------
# Get All Students
# -------------------------------------------------------------
@admin_bp.route("/students", methods=["GET"])
@admin_required
def get_all_students():

    students = StudentProfile.query.order_by(
        StudentProfile.created_at.desc()
    ).all()

    data = []

    for student in students:

        data.append({

            "id": student.id,

            "full_name": student.full_name,

            "roll_number": student.roll_number,

            "department": student.department,

            "branch": student.branch,

            "current_year": student.current_year,

            "cgpa": float(student.cgpa),

            "placement_status": student.placement_status,

            "email": student.user.email,

            "phone": student.phone,

            "is_active": student.user.is_active,

            "is_blacklisted": student.user.is_blacklisted

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Student Details
# -------------------------------------------------------------
@admin_bp.route("/student/<string:student_id>", methods=["GET"])
@admin_required
def get_student(student_id):

    student = db.session.get(
        StudentProfile,
        student_id
    )

    if not student:

        return jsonify({

            "success": False,

            "message": "Student not found."

        }), 404

    return jsonify({

        "success": True,

        "data": {

            "id": student.id,

            "full_name": student.full_name,

            "roll_number": student.roll_number,

            "department": student.department,

            "branch": student.branch,

            "current_year": student.current_year,

            "cgpa": float(student.cgpa),

            "skills": student.skills,

            "certifications": student.certifications,

            "linkedin_url": student.linkedin_url,

            "github_url": student.github_url,

            "resume_url": student.resume_url,

            "placement_status": student.placement_status,

            "email": student.user.email,

            "phone": student.phone,

            "is_active": student.user.is_active,

            "is_blacklisted": student.user.is_blacklisted,

            "created_at": student.created_at.isoformat()

        }

    }), 200

# -------------------------------------------------------------
# Search Students
# -------------------------------------------------------------
@admin_bp.route("/students/search", methods=["GET"])
@admin_required
def search_students():

    query = request.args.get("q", "").strip()

    students = StudentProfile.query.join(User).filter(

        db.or_(

            StudentProfile.full_name.ilike(f"%{query}%"),

            StudentProfile.roll_number.ilike(f"%{query}%"),

            User.email.ilike(f"%{query}%")

        )

    ).all()

    data = []

    for student in students:

        data.append({

            "id": student.id,

            "full_name": student.full_name,

            "roll_number": student.roll_number,

            "branch": student.branch,

            "department": student.department,

            "email": student.user.email,

            "placement_status": student.placement_status,

            "is_active": student.user.is_active,

            "is_blacklisted": student.user.is_blacklisted

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Activate Student
# -------------------------------------------------------------
@admin_bp.route("/student/<string:student_id>/activate", methods=["PUT"])
@admin_required
def activate_student(student_id):

    student = db.session.get(
        StudentProfile,
        student_id
    )

    if not student:

        return jsonify({

            "success": False,

            "message": "Student not found."

        }), 404

    student.user.is_active = True

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Student activated successfully."

    }), 200

# -------------------------------------------------------------
# Deactivate Student
# -------------------------------------------------------------
@admin_bp.route("/student/<string:student_id>/deactivate", methods=["PUT"])
@admin_required
def deactivate_student(student_id):

    student = db.session.get(
        StudentProfile,
        student_id
    )

    if not student:

        return jsonify({

            "success": False,

            "message": "Student not found."

        }), 404

    student.user.is_active = False

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Student deactivated successfully."

    }), 200

# -------------------------------------------------------------
# Blacklist Student
# -------------------------------------------------------------
@admin_bp.route("/student/<string:student_id>/blacklist", methods=["PUT"])
@admin_required
def blacklist_student(student_id):

    student = db.session.get(
        StudentProfile,
        student_id
    )

    if not student:

        return jsonify({

            "success": False,

            "message": "Student not found."

        }), 404

    body = request.get_json(silent=True) or {}

    student.user.is_blacklisted = True

    student.user.blacklist_reason = body.get("reason")

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Student blacklisted successfully."

    }), 200

# -------------------------------------------------------------
# Remove Student
# -------------------------------------------------------------
@admin_bp.route("/student/<string:student_id>", methods=["DELETE"])
@admin_required
def delete_student(student_id):

    student = db.session.get(
        StudentProfile,
        student_id
    )

    if not student:

        return jsonify({

            "success": False,

            "message": "Student not found."

        }), 404

    student.user.is_active = False

    student.user.is_blacklisted = True

    student.user.blacklist_reason = "Removed by admin"

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Student removed successfully."

    }), 200

# -------------------------------------------------------------
# Pending Placement Drives
# -------------------------------------------------------------
@admin_bp.route("/placement-drives/pending", methods=["GET"])
@admin_required
def get_pending_placement_drives():

    drives = PlacementDrive.query.filter_by(
        status="draft"
    ).order_by(
        PlacementDrive.created_at.desc()
    ).all()

    data = []

    for drive in drives:

        data.append({

            "id": drive.id,

            "company_id": drive.company.id,

            "company_name": drive.company.company_name,

            "job_title": drive.job_title,

            "job_type": drive.job_type,

            "location": drive.location,

            "ctc_lpa": float(drive.ctc_lpa),

            "application_deadline": drive.application_deadline.isoformat(),

            "drive_date": drive.drive_date.isoformat(),

            "created_at": drive.created_at.isoformat()

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Approve Placement Drive
# -------------------------------------------------------------
@admin_bp.route("/placement-drive/<string:drive_id>/approve", methods=["PUT"])
@admin_required
def approve_placement_drive(drive_id):

    drive = db.session.get(
        PlacementDrive,
        drive_id
    )

    if not drive:

        return jsonify({

            "success": False,

            "message": "Placement drive not found."

        }), 404

    if drive.status == "active":

        return jsonify({

            "success": False,

            "message": "Placement drive already approved."

        }), 409

    drive.status = "active"

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Placement drive approved successfully."

    }), 200

# -------------------------------------------------------------
# Reject Placement Drive
# -------------------------------------------------------------
@admin_bp.route("/placement-drive/<string:drive_id>/reject", methods=["PUT"])
@admin_required
def reject_placement_drive(drive_id):

    drive = db.session.get(
        PlacementDrive,
        drive_id
    )

    if not drive:

        return jsonify({

            "success": False,

            "message": "Placement drive not found."

        }), 404

    if drive.status == "active":

        return jsonify({

            "success": False,

            "message": "Placement drive already approved."

        }), 409

    drive.status = "cancelled"

    db.session.commit()

    return jsonify({

        "success": True,

        "message": "Placement drive rejected successfully."

    }), 200

# -------------------------------------------------------------
# All Placement Drives
# -------------------------------------------------------------
@admin_bp.route("/placement-drives", methods=["GET"])
@admin_required
def get_all_placement_drives():

    drives = PlacementDrive.query.order_by(
        PlacementDrive.created_at.desc()
    ).all()

    data = []

    for drive in drives:

        data.append({

            "id": drive.id,

            "company_name": drive.company.company_name,

            "job_title": drive.job_title,

            "job_type": drive.job_type,

            "location": drive.location,

            "status": drive.status,

            "ctc_lpa": float(drive.ctc_lpa),

            "application_deadline": drive.application_deadline.isoformat(),

            "drive_date": drive.drive_date.isoformat(),

            "applications": len(drive.applications)

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200

# -------------------------------------------------------------
# Placement Drive Details
# -------------------------------------------------------------
@admin_bp.route("/placement-drive/<string:drive_id>", methods=["GET"])
@admin_required
def get_placement_drive(drive_id):

    drive = db.session.get(
        PlacementDrive,
        drive_id
    )

    if not drive:

        return jsonify({

            "success": False,

            "message": "Placement drive not found."

        }), 404

    return jsonify({

        "success": True,

        "data": {

            "id": drive.id,

            "company_name": drive.company.company_name,

            "job_title": drive.job_title,

            "job_description": drive.job_description,

            "job_type": drive.job_type,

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
# Search Placement Drives
# -------------------------------------------------------------
@admin_bp.route("/placement-drives/search", methods=["GET"])
@admin_required
def search_placement_drives():

    query = request.args.get("q", "").strip()

    drives = PlacementDrive.query.join(CompanyProfile).filter(

        db.or_(

            PlacementDrive.job_title.ilike(f"%{query}%"),

            CompanyProfile.company_name.ilike(f"%{query}%")

        )

    ).all()

    data = []

    for drive in drives:

        data.append({

            "id": drive.id,

            "company_name": drive.company.company_name,

            "job_title": drive.job_title,

            "status": drive.status,

            "location": drive.location,

            "applications": len(drive.applications)

        })

    return jsonify({

        "success": True,

        "data": data

    }), 200


# -------------------------------------------------------------
# All Student Applications
# -------------------------------------------------------------
@admin_bp.route("/applications", methods=["GET"])
@admin_required
def get_all_applications():
    apps = Application.query.order_by(Application.applied_at.desc()).all()
    data = []
    for app in apps:
        data.append({
            "id": app.id,
            "student_name": app.student.full_name,
            "student_id": app.student.id,
            "drive_title": app.drive.job_title,
            "company_name": app.drive.company.company_name,
            "applied_at": app.applied_at.isoformat(),
            "status": app.status
        })
    return jsonify({
        "success": True,
        "data": data
    }), 200


# -------------------------------------------------------------
# Student Application Details
# -------------------------------------------------------------
@admin_bp.route("/application/<string:app_id>", methods=["GET"])
@admin_required
def get_admin_application_details(app_id):
    app = db.session.get(Application, app_id)
    if not app:
        return jsonify({
            "success": False,
            "message": "Application not found."
        }), 404
    return jsonify({
        "success": True,
        "data": {
            "id": app.id,
            "student_name": app.student.full_name,
            "department": app.student.department,
            "drive_title": app.drive.job_title,
            "company_name": app.drive.company.company_name,
            "applied_at": app.applied_at.isoformat(),
            "status": app.status,
            "resume_url": app.student.resume_url,
            "student_remarks": app.student_remarks,
            "company_remarks": app.company_remarks
        }
    }), 200

# -------------------------------------------------------------
# Trigger Interview Reminders (Manual test)
# -------------------------------------------------------------
@admin_bp.route("/trigger-reminders", methods=["POST"])
@admin_required
def trigger_reminders():
    from tasks import send_interview_reminders
    res = send_interview_reminders()
    return jsonify({
        "success": True,
        "message": "Reminders scan triggered manually.",
        "detail": res
    }), 200
