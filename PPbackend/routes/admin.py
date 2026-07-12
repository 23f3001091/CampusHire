from datetime import datetime

from flask import Blueprint, jsonify, request

from models import (
    db,
    CompanyProfile
)

from utils.decorators import admin_required

#-------------------------------------------------------------Pending Companies Route---------------------------------------------------------------
admin_bp = Blueprint("admin", __name__)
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