from functools import wraps

from flask import jsonify
from flask_jwt_extended import (
    jwt_required,
    get_jwt,
    get_jwt_identity
)

from models import User

def role_required(required_role):
    """
    Ensures the authenticated user has the required role.
    """

    def decorator(fn):

        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):

            claims = get_jwt()
            user_id = get_jwt_identity()

            user = User.query.get(user_id)

            if not user:
                return jsonify({
                    "success": False,
                    "message": "User not found."
                }), 404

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

            if claims.get("role") != required_role:

                return jsonify({
                    "success": False,
                    "message": "You are not authorized to access this resource."
                }), 403

            return fn(*args, **kwargs)

        return wrapper

    return decorator


student_required = role_required("student")

company_required = role_required("company")

admin_required = role_required("admin")

def login_required(fn):
    """
    Ensures the authenticated user exists and is active.
    Can be used by any authenticated role.
    """

    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):

        user_id = get_jwt_identity()

        user = User.query.get(user_id)

        if not user:
            return jsonify({
                "success": False,
                "message": "User not found."
            }), 404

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

        return fn(*args, **kwargs)

    return wrapper