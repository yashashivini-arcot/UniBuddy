from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'Student', 'Coordinator', 'Admin'
    name = db.Column(db.String(100))
    department = db.Column(db.String(100))

class Event(db.Model):
    __tablename__ = 'events'
    id = db.Column(db.Integer, primary_key=True)
    coordinator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    title = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    venue = db.Column(db.String(200))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Venue(db.Model):
    __tablename__ = 'venues'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50)) # e.g., Auditorium, Seminar Hall, Laboratory
    capacity = db.Column(db.Integer)

class Equipment(db.Model):
    __tablename__ = 'equipment'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    total_quantity = db.Column(db.Integer, default=0)
    initial_quantity = db.Column(db.Integer, default=0)

class VenueRequest(db.Model):
    __tablename__ = 'venue_requests'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    event_name = db.Column(db.String(100), nullable=False)
    event_type = db.Column(db.String(50))
    organizing_body = db.Column(db.String(100))
    event_date = db.Column(db.Date)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    venue = db.Column(db.String(100))
    requirements = db.Column(db.Text)
    status = db.Column(db.String(20), default='Pending') # Pending, Approved, Rejected
    rejection_reason = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EquipmentRequest(db.Model):
    __tablename__ = 'equipment_requests'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    equipment_type = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    purpose = db.Column(db.Text, nullable=False)
    required_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Pending') # Pending, Approved, Rejected
    rejection_reason = db.Column(db.Text, nullable=True) # Optional reason for rejection
    is_returned = db.Column(db.Boolean, default=False)
    requester = db.relationship('User', backref='equipment_requests')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class LibraryRequest(db.Model):
    __tablename__ = 'library_requests'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    book_title = db.Column(db.String(200))
    author = db.Column(db.String(100))
    borrow_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TherapistAppointment(db.Model):
    __tablename__ = 'therapist_appointments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    preferred_date = db.Column(db.Date)
    preferred_time = db.Column(db.Time)
    mode = db.Column(db.String(50)) # 'In-person' or 'Online'
    reason = db.Column(db.Text)
    status = db.Column(db.String(20), default='Pending') # Pending, Approved, Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EventReport(db.Model):
    __tablename__ = 'event_reports'
    id = db.Column(db.Integer, primary_key=True)
    coordinator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    event_name = db.Column(db.String(200), nullable=False)
    venue = db.Column(db.String(100))
    event_date = db.Column(db.Date)
    organizer = db.Column(db.String(100))
    drive_link = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
