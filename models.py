from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    full_name = db.Column(db.String(100))
    role = db.Column(db.String(20), default='employee')  # admin, hr, committee, employee
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(255))
    details = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='logs')

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    national_id = db.Column(db.String(20), unique=True, nullable=False)
    job_title = db.Column(db.String(100))
    department = db.Column(db.String(100))
    hire_date = db.Column(db.Date)
    qualification = db.Column(db.String(100))
    grade = db.Column(db.String(20)) # الدرجة
    category = db.Column(db.String(20)) # الفئة
    allowance = db.Column(db.Integer, default=0) # العلاوة
    
    documents = db.relationship('Document', backref='employee', lazy=True)
    settlements = db.relationship('Settlement', backref='employee', lazy=True)
    promotions = db.relationship('Promotion', backref='employee', lazy=True)

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50)) # e.g., 'qualification', 'id', 'other'
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class Settlement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    type = db.Column(db.String(50)) # qualification, seniority, financial, administrative
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending') # pending, hr_review, committee, approved, rejected
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    decision_date = db.Column(db.DateTime)
    decision_notes = db.Column(db.Text)

class Promotion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    type = db.Column(db.String(50)) # periodic, exceptional
    current_grade = db.Column(db.String(20))
    target_grade = db.Column(db.String(20))
    due_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='pending')
    committee_decision = db.Column(db.String(20)) # approved, rejected

class CommitteeMeeting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='scheduled') # scheduled, completed
    minutes = db.Column(db.Text) # محضر الاجتماع

class Decision(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    content = db.Column(db.Text)
    type = db.Column(db.String(50)) # settlement, promotion
    date = db.Column(db.DateTime, default=datetime.utcnow)
    is_final = db.Column(db.Boolean, default=False)
    file_path = db.Column(db.String(255))
