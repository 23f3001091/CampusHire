import uuid
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import UUID  # Generic UUID fallback works perfectly too

db = SQLAlchemy()

# ==========================================
# CORE TABLES (Authentication & Role Data)
# ==========================================

class User(db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('admin', 'student', 'company', name='role_enum'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_blacklisted = db.Column(db.Boolean, default=False)
    blacklist_reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 1:1 Relationships to extensions
    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade="all, delete-orphan")
    company_profile = db.relationship('CompanyProfile', backref='user', uselist=False, cascade="all, delete-orphan")
    
    # Support relationships
    notifications = db.relationship('Notification', backref='user', lazy=True)
    audit_logs = db.relationship('AuditLog', backref='actor', foreign_keys='AuditLog.actor_id', lazy=True)


class StudentProfile(db.Model):
    __tablename__ = 'student_profile'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False, unique=True)
    full_name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    current_year = db.Column(db.Integer, nullable=False)
    cgpa = db.Column(db.Numeric(4, 2), nullable=False)  # Handles decimals like 8.54 nicely
    resume_url = db.Column(db.String(255), nullable=True)
    skills = db.Column(db.JSON, nullable=True)          # Storing arrays/tags cleanly
    certifications = db.Column(db.JSON, nullable=True)  # Storing list of structural text
    linkedin_url = db.Column(db.String(255), nullable=True)
    github_url = db.Column(db.String(255), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    placement_status = db.Column(db.Enum('open', 'placed', 'not_interested', name='placement_status_enum'), default='open')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    applications = db.relationship('Application', backref='student', lazy=True)
    offers = db.relationship('Offer', backref='student', lazy=True)


class CompanyProfile(db.Model):
    __tablename__ = 'company_profile'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False, unique=True)
    company_name = db.Column(db.String(150), nullable=False)
    industry = db.Column(db.String(100), nullable=False)
    website = db.Column(db.String(255), nullable=True)
    hr_name = db.Column(db.String(100), nullable=False)
    hr_email = db.Column(db.String(120), nullable=False)
    hr_phone = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=True)
    logo_url = db.Column(db.String(255), nullable=True)
    approval_status = db.Column(db.Enum('pending', 'approved', 'rejected', name='approval_status_enum'), default='pending')
    rejection_reason = db.Column(db.Text, nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    placement_drives = db.relationship('PlacementDrive', backref='company', lazy=True)


# ==========================================
# DRIVE & APPLICATION TRACKING TABLES
# ==========================================

class PlacementDrive(db.Model):
    __tablename__ = 'placement_drive'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('company_profile.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    job_type = db.Column(db.Enum('full_time', 'internship', 'fte_intern', name='job_type_enum'), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    ctc_lpa = db.Column(db.Numeric(5, 2), nullable=False)
    eligible_branches = db.Column(db.JSON, nullable=False) # Programmatic list check approach supported here!
    min_cgpa = db.Column(db.Numeric(4, 2), nullable=False)
    eligible_year = db.Column(db.Integer, nullable=False)
    max_backlogs = db.Column(db.Integer, default=0, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    application_deadline = db.Column(db.Date, nullable=False)
    drive_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.Enum('draft', 'active', 'completed', 'cancelled', name='drive_status_enum'), default='draft')
    # REMOVED: rejection_reason is moved completely into Application table as requested
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    applications = db.relationship('Application', backref='drive', lazy=True)
    offers = db.relationship('Offer', backref='drive', lazy=True)

    def is_student_eligible_year(self, student_year):
        # 100 means "Anyone"
        if self.eligible_year == 100:
            return True
        # 30 means "3rd Year & Above"
        elif self.eligible_year == 30:
            return student_year >= 3
        # 40 means "Recent Passouts" (which corresponds to year 4)
        elif self.eligible_year == 40:
            return student_year == 4
        # Standard check
        return student_year == self.eligible_year



class Application(db.Model):
    __tablename__ = 'application'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = db.Column(db.String(36), db.ForeignKey('student_profile.id'), nullable=False)
    drive_id = db.Column(db.String(36), db.ForeignKey('placement_drive.id'), nullable=False)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum('applied', 'shortlisted', 'interviewing', 'selected', 'rejected', name='app_status_enum'), default='applied')
    student_remarks = db.Column(db.Text, nullable=True)
    company_remarks = db.Column(db.Text, nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True) # ADDED HERE from placement drive!
    status_updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    interviews = db.relationship('Interview', backref='application', lazy=True, cascade="all, delete-orphan")
    offer = db.relationship('Offer', backref='application', uselist=False, cascade="all, delete-orphan") # 1:0-1 strict mapping


class Interview(db.Model):
    __tablename__ = 'interview'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    application_id = db.Column(db.String(36), db.ForeignKey('application.id'), nullable=False)
    round_number = db.Column(db.Integer, nullable=False)
    round_name = db.Column(db.String(100), nullable=False) # e.g., Technical Round 1, HR Round
    scheduled_at = db.Column(db.DateTime, nullable=False)
    mode = db.Column(db.Enum('online', 'offline', name='interview_mode_enum'), nullable=False)
    location_or_link = db.Column(db.String(255), nullable=False) # Room Info or Google Meet Link
    result = db.Column(db.Enum('pending', 'cleared', 'failed', name='interview_result_enum'), default='pending')


# ==========================================
# SUPPORT TABLES
# ==========================================

class Offer(db.Model):
    __tablename__ = 'offer'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    application_id = db.Column(db.String(36), db.ForeignKey('application.id'), unique=True, nullable=False)
    drive_id = db.Column(db.String(36), db.ForeignKey('placement_drive.id'), nullable=False)  # Denormalized for metrics
    student_id = db.Column(db.String(36), db.ForeignKey('student_profile.id'), nullable=False)  # Denormalized for metrics
    ctc_lpa = db.Column(db.Numeric(5, 2), nullable=False)
    designation = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    joining_date = db.Column(db.Date, nullable=True)
    offer_letter_url = db.Column(db.String(255), nullable=True)
    status = db.Column(db.Enum('issued', 'accepted', 'declined', 'revoked', name='offer_status_enum'), default='issued')
    issued_at = db.Column(db.DateTime, default=datetime.utcnow)
    responded_at = db.Column(db.DateTime, nullable=True)


class Notification(db.Model):
    __tablename__ = 'notification'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.Enum('drive', 'application', 'offer', 'system', name='notification_type_enum'), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    ref_id = db.Column(db.String(36), nullable=True) # Pointing to targeted entity UUID without strict enforcement
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AuditLog(db.Model):
    __tablename__ = 'audit_log'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    actor_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False)       # e.g., 'CREATE', 'UPDATE', 'DELETE'
    entity_type = db.Column(db.String(50), nullable=False)  # e.g., 'placement_drive', 'user'
    entity_id = db.Column(db.String(36), nullable=False)
    old_value = db.Column(db.JSON, nullable=True)
    new_value = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)