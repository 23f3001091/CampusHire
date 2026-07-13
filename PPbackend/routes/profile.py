from decimal import Decimal, InvalidOperation
from flask import Blueprint, jsonify, request

from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity,
    get_jwt
)

from models import (
    db,
    User,
    StudentProfile,
    CompanyProfile
)

from utils.decorators import (
    student_required,
    company_required
)
from utils.validators import validate_student_profile, validate_company_profile

profile_bp = Blueprint("profile", __name__)

#-------------------------------------------------------------Get Profile Route---------------------------------------------------------------
@profile_bp.route("/me", methods=["GET"])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    response = {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "profile_completed": False
    }

    if user.role == "student":
        if user.student_profile:
            response["profile_completed"] = True
            response["profile"] = {
                "full_name": user.student_profile.full_name,
                "roll_number": user.student_profile.roll_number,
                "branch": user.student_profile.branch,
                "department": user.student_profile.department,
                "current_year": user.student_profile.current_year,
                "cgpa": float(user.student_profile.cgpa)
            }

    elif user.role == "company":
        if user.company_profile:
            is_approved = user.company_profile.approval_status == "approved"
            response["profile_completed"] = True
            response["approval_status"] = user.company_profile.approval_status
            response["can_access_dashboard"] = is_approved
            if user.company_profile.approval_status == "rejected":
                response["rejection_reason"] = user.company_profile.rejection_reason
            response["profile"] = {
                "company_name": user.company_profile.company_name,
                "industry": user.company_profile.industry,
                "website": user.company_profile.website,
                "hr_name": user.company_profile.hr_name,
                "hr_email": user.company_profile.hr_email,
                "hr_phone": user.company_profile.hr_phone,
                "description": user.company_profile.description
            }

    elif user.role == "admin":
        response["profile_completed"] = True
        response["can_access_dashboard"] = True

    return jsonify({
        "success": True,
        "data": response
    }), 200

#-------------------------------------------------------------Update Student Profile Route---------------------------------------------------------------
@profile_bp.route("/student", methods=["POST"])
@student_required
def complete_student_profile():
    # 1. Resolve Identity via Token (Fixed g.current_user bug)
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"success": False, "message": "User context not found."}), 404

    # 2. Pre-emptive guard checks before unpacking input data (Optimized ordering)
    if user.student_profile:
        return jsonify({"success": False, "message": "Profile already exists."}), 409

    data = request.get_json(silent=True)
    validated_data, error = validate_student_profile(data)
    if error:
        return jsonify({"success": False, "message": error}), 400

    if StudentProfile.query.filter_by(roll_number=validated_data["roll_number"]).first():
        return jsonify({"success": False, "message": "Roll number already exists."}), 409

    profile = StudentProfile(user_id=user.id, **validated_data)
    db.session.add(profile)
    db.session.commit()

    return jsonify({"success": True, "message": "Student profile created successfully."}), 201

# ------------------------------------------------------------POST Complete Company Profile---------------------------------------------------------------------
@profile_bp.route("/company", methods=["POST"])
@company_required
def complete_company_profile():
    # 1. Resolve Identity via Token (Fixed g.current_user bug)
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"success": False, "message": "User context not found."}), 404

    # 2. Pre-emptive guard check
    if user.company_profile:
        return jsonify({"success": False, "message": "Company profile already exists."}), 409

    data = request.get_json(silent=True)
    validated_data, error = validate_company_profile(data)
    if error:
        return jsonify({"success": False, "message": error}), 400

    # Default recruiters to an unapproved state until reviewed by an administrator
    profile = CompanyProfile(
        user_id=user.id,
        approval_status="pending",
        **validated_data
    )
    db.session.add(profile)
    db.session.commit()

    return jsonify({"success": True, "message": "Company profile submitted successfully for admin review."}), 201