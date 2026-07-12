from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash
from models import db, User

from utils.validators import (
    validate_email,
    validate_password,
    validate_role
)
from utils.auth import generate_access_token

auth_bp = Blueprint("auth", __name__)

# ------------------------------------------------Register Route---------------------------------------------------------------
@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body must be JSON."
        }), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    role = data.get("role", "").strip().lower()

    # Validate Email
    valid, message = validate_email(email)
    if not valid:
        return jsonify({"message": message}), 400

    # Validate Password
    valid, message = validate_password(password)
    if not valid:
        return jsonify({"message": message}), 400

    # Validate Role
    valid, message = validate_role(role)
    if not valid:
        return jsonify({"message": message}), 400

    # Check duplicate email
    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "success": False,
            "message": "Email already registered."
        }), 409

    hashed_password = generate_password_hash(
        password,
        method="pbkdf2:sha256"
    )

    user = User(
        email=email,
        password_hash=hashed_password,
        role=role,
        is_active=True,
        is_blacklisted=False
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Account created successfully.",
        "data": {
            "role": role
        }
    }), 201

# -------------------------------------------------------------Login Route---------------------------------------------------------------
@auth_bp.route("/login", methods=["POST"])
def login():
    
    data = request.get_json(silent=True) 
    
    # This checks if data is missing OR if it parsed as anything other than a dictionary (like a string)
    if not data or not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Request body must be a valid JSON object."
        }), 400 

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    if not user.is_active:
        return jsonify({
            "success": False,
            "message": "Account is inactive."
        }), 403

    if user.is_blacklisted:
        return jsonify({
            "success": False,
            "message": "Account has been blacklisted."
        }), 403

    # Dynamic onboarding status evaluations
    profile_completed = False
    if user.role == "student":
        profile_completed = user.student_profile is not None
    elif user.role == "company":
        profile_completed = user.company_profile is not None
    elif user.role == "admin":
        profile_completed = True  # Admins do not require separate profiles

    access_token = generate_access_token(user)

    return jsonify({
        "success": True,
        "message": "Login successful.",
        "data": {
            "access_token": access_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role,
                "profile_completed": profile_completed
            }
        }
    }), 200