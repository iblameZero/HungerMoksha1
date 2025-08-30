from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    role = db.Column(db.String(20), nullable=False, default='donor')  # donor, ngo, admin
    verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    donations = db.relationship('Donation', backref='donor_user', lazy=True, foreign_keys='Donation.donor_id')
    ngo = db.relationship('NGO', backref='user', uselist=False)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class NGO(db.Model):
    __tablename__ = 'ngos'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    registration_number = db.Column(db.String(100), unique=True, nullable=False)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    description = db.Column(db.Text)
    food_types_accepted = db.Column(db.Text)  # JSON string of accepted food types
    verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    claimed_donations = db.relationship('Donation', backref='claiming_ngo', lazy=True, foreign_keys='Donation.claimed_by_ngo_id')
    requested_donations = db.relationship('Donation', backref='requesting_ngo', lazy=True, foreign_keys='Donation.requested_by_ngo_id')
    
    def __repr__(self):
        return f'<NGO {self.name}>'

class Donation(db.Model):
    __tablename__ = 'donations'
    
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    donor_name = db.Column(db.String(100), nullable=False)
    donor_phone = db.Column(db.String(20))
    pickup_address = db.Column(db.Text, nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    pickup_time = db.Column(db.DateTime, nullable=False)
    
    # Enhanced food details
    food_type = db.Column(db.String(100), nullable=False)  # dropdown value
    food_description = db.Column(db.Text)
    quantity = db.Column(db.Float, nullable=False)
    quantity_unit = db.Column(db.String(20), nullable=False)  # kg, grams, liters, packets, etc.
    
    # Date handling
    donation_date = db.Column(db.Date, default=datetime.utcnow().date())
    best_before_date = db.Column(db.Date, nullable=False)
    expiry_hours = db.Column(db.Integer)  # hours until expiry
    
    # Status and claiming
    status = db.Column(db.String(20), default='available')  # available, requested, accepted, completed, expired, cancelled
    requested_by_ngo_id = db.Column(db.Integer, db.ForeignKey('ngos.id'), nullable=True)
    requested_at = db.Column(db.DateTime, nullable=True)
    claimed_by_ngo_id = db.Column(db.Integer, db.ForeignKey('ngos.id'), nullable=True)
    claimed_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    def __repr__(self):
        return f'<Donation {self.food_type} by {self.donor_name}>'
    
    def is_expired(self):
        """Check if donation has passed best before date"""
        return datetime.utcnow().date() > self.best_before_date