from datetime import datetime

from flask import Blueprint, jsonify, request

from models import (
    db,
    User,
    CompanyProfile,
    StudentProfile,
    PlacementDrive,
    Application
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