from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
import config
import os
from models import *
from datetime import datetime
from routes.auth import auth_bp
from routes.profile import profile_bp
from routes.admin import admin_bp
from routes.company import company_bp
from routes.student import student_bp
from routes.notification import notification_bp
from celery_app import init_celery

# Initialize Flask app
app = Flask(__name__)

# Load configuration from config.py
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = config.SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = config.SQLALCHEMY_TRACK_MODIFICATIONS
app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = config.JWT_ACCESS_TOKEN_EXPIRES
app.config['DEBUG'] = config.DEBUG
app.config['CELERY_BROKER_URL'] = config.CELERY_BROKER_URL
app.config['CELERY_RESULT_BACKEND'] = config.CELERY_RESULT_BACKEND

# Initialize Celery
celery_app = init_celery(app)


# register blueprints 
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(profile_bp, url_prefix="/api/profile")
app.register_blueprint(admin_bp, url_prefix="/api/admin")
app.register_blueprint(company_bp, url_prefix="/api/company")
app.register_blueprint(student_bp, url_prefix="/api/student")
app.register_blueprint(notification_bp, url_prefix="/api/notification")
# Initialize extensions
db.init_app(app)
CORS(app)
jwt = JWTManager(app)

# Create the database tables programmatically
with app.app_context():
    db.create_all()
    # Create static directories
    os.makedirs("static/exports", exist_ok=True)
    os.makedirs("static/reports", exist_ok=True)
    print("Database and tables created successfully!")

    # PRE-SEED ADMIN LOGIC
    # Check if any admin account already exists to avoid duplicate entries 
    admin_exists = User.query.filter_by(role='admin').first()
    
    if not admin_exists:
        print("No admin account found. Pre-seeding default admin...")
        
        # Generate a secure password hash for the initial admin login
        hashed_password = generate_password_hash("admin123", method="pbkdf2:sha256")
        
        default_admin = User(
            email="admin@placement.edu",
            password_hash=hashed_password,
            role="admin",
            is_active=True,
            is_blacklisted=False
        )
        
        db.session.add(default_admin)
        db.session.commit()
        print("Default admin account ('admin@placement.edu' / 'admin123') seeded successfully!")
    else:
        print("Admin account already exists. Skipping database seeding.")

#main entry point
if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5000)