from flask import Flask, render_template, request, redirect, session, flash, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekmate.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'trekmate_secret_key_2024'

db = SQLAlchemy(app)




class TrekMateUser(db.Model):
    __tablename__ = 'trekmate_user'
    trekmate_user_id = db.Column(db.Integer, primary_key=True)
    trekmate_name = db.Column(db.String(50), nullable=False)
    trekmate_email = db.Column(db.String(50), unique=True, nullable=False)
    trekmate_password_hash = db.Column(db.String(256), nullable=False)
    trekmate_role = db.Column(db.String(20), nullable=False)
    trekmate_phone = db.Column(db.String(15))
    trekmate_age = db.Column(db.Integer)
    trekmate_city = db.Column(db.String(50))
    trekmate_status = db.Column(db.String(20), default='active')
    trekmate_is_blacklisted = db.Column(db.Boolean, default=False)
    trekmate_created_at = db.Column(db.DateTime, default=datetime.utcnow)
    

    bookings = db.relationship('TrekMateBooking', backref='user', lazy=True)
    reviews = db.relationship('TrekMateReview', backref='user', lazy=True)


class TrekMateStaffProfile(db.Model):
    __tablename__ = 'trekmate_staff_profile'
    trekmate_staff_id = db.Column(db.Integer, primary_key=True)
    trekmate_user_id = db.Column(db.Integer, db.ForeignKey('trekmate_user.trekmate_user_id'), nullable=False, unique=True)
    trekmate_experience_years = db.Column(db.Integer, default=0)
    trekmate_specialization = db.Column(db.String(150))
    trekmate_certifications = db.Column(db.String(300))
    trekmate_bio = db.Column(db.Text)
    trekmate_status = db.Column(db.String(20), default='pending')
    trekmate_joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    
    user = db.relationship('TrekMateUser', foreign_keys=[trekmate_user_id])
    treks = db.relationship('TrekMateTrek', backref='staff_profile', lazy=True)


class TrekMateTrek(db.Model):
    __tablename__ = 'trekmate_trek'
    trekmate_trek_id = db.Column(db.Integer, primary_key=True)
    trekmate_name = db.Column(db.String(50), nullable=False)
    trekmate_description = db.Column(db.String(200))
    trekmate_location = db.Column(db.String(100))
    trekmate_difficulty = db.Column(db.String(20))
    trekmate_duration = db.Column(db.Integer)
    trekmate_fee = db.Column(db.Integer)
    trekmate_staff_id = db.Column(db.Integer, db.ForeignKey('trekmate_staff_profile.trekmate_staff_id'))
    trekmate_total_slots = db.Column(db.Integer, default=20)
    trekmate_available_slots = db.Column(db.Integer, default=20)
    trekmate_altitude_m = db.Column(db.Integer)
    trekmate_start_date = db.Column(db.Date)
    trekmate_end_date = db.Column(db.Date)
    trekmate_status = db.Column(db.String(20), default='Pending')
    trekmate_created_at = db.Column(db.DateTime, default=datetime.utcnow)
    trekmate_updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    bookings = db.relationship('TrekMateBooking', backref='trek', lazy=True)
    reviews = db.relationship('TrekMateReview', backref='trek', lazy=True)


class TrekMateBooking(db.Model):
    __tablename__ = 'trekmate_booking'
    trekmate_booking_id = db.Column(db.Integer, primary_key=True)
    trekmate_user_id = db.Column(db.Integer, db.ForeignKey('trekmate_user.trekmate_user_id'))
    trekmate_trek_id = db.Column(db.Integer, db.ForeignKey('trekmate_trek.trekmate_trek_id'))
    trekmate_booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    trekmate_participants = db.Column(db.Integer, default=1)
    trekmate_status = db.Column(db.String(20), default='Booked')
    trekmate_payment_status = db.Column(db.String(20), default='Pending')
    trekmate_special_notes = db.Column(db.Text)
    trekmate_cancelled_at = db.Column(db.DateTime)
    trekmate_completed_at = db.Column(db.DateTime)


class TrekMateReview(db.Model):
    __tablename__ = 'trekmate_review'
    trekmate_review_id = db.Column(db.Integer, primary_key=True)
    trekmate_user_id = db.Column(db.Integer, db.ForeignKey('trekmate_user.trekmate_user_id'))
    trekmate_trek_id = db.Column(db.Integer, db.ForeignKey('trekmate_trek.trekmate_trek_id'))
    trekmate_rating = db.Column(db.Integer)
    trekmate_comment = db.Column(db.Text)
    trekmate_created_at = db.Column(db.DateTime, default=datetime.utcnow)




    ).first()
def create_demo_accounts():
    """Create demo accounts for testing"""

    # Admin Account
    admin = TrekMateUser.query.filter_by(trekmate_email='admin@trekmate.com').first()

    if not admin:
        admin = TrekMateUser(
            trekmate_name='Admin User',
            trekmate_email='admin@trekmate.com',
            trekmate_password_hash=generate_password_hash('admin123'),
            trekmate_role='Admin',
            trekmate_phone='9999999999',
            trekmate_city='Admin City'
        )
        db.session.add(admin)
        print(" Admin account created")
    else:
        print("ℹ Admin already exists")

    
    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        create_demo_accounts()

    app.run(debug=True)