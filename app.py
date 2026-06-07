from flask import Flask,render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekmate.db'

db = SQLAlchemy(app)



class TrekMateUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(15))
    age = db.Column(db.Integer)
    city = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship(
        'TrekMateBooking',
        backref='user',
        lazy=True
    )

    reviews = db.relationship(
        'TrekMateReview',
        backref='user',
        lazy=True
    )

   


class TrekMateStaffProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('trek_mate_user.id'),
        nullable=False,
        unique=True
    )

    experience_years = db.Column(db.Integer, default=0)
    specialization = db.Column(db.String(150))
    certifications = db.Column(db.String(300))
    bio = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    treks = db.relationship(
        'TrekMateTrek',
        backref='staff',
        lazy=True
    )

    


class TrekMateTrek(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    location = db.Column(db.String(100))
    difficulty = db.Column(db.String(20))
    duration = db.Column(db.Integer)
    fee = db.Column(db.Integer)

    coor_id = db.Column(
        db.Integer,
        db.ForeignKey('trek_mate_staff_profile.id')
    )

    total_slots = db.Column(db.Integer, default=20)
    available_slots = db.Column(db.Integer, default=20)
    altitude_m = db.Column(db.Integer)

    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)

    status = db.Column(db.String(20), default='Pending')

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    bookings = db.relationship(
        'TrekMateBooking',
        backref='trek',
        lazy=True
    )

    reviews = db.relationship(
        'TrekMateReview',
        backref='trek',
        lazy=True
    )

    equipment = db.relationship(
        'TrekMateEquipment',
        backref='trek',
        lazy=True
    )
    

# TrekMate Booking Model
class TrekMateBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('trek_mate_user.id')
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey('trek_mate_trek.id')
    )

    booking_date = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    participants = db.Column(db.Integer, default=1)
    status = db.Column(db.String(20), default='Booked')
    payment_status = db.Column(db.String(20), default='Pending')
    special_notes = db.Column(db.Text)

    cancelled_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)

class TrekMateReview(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('trek_mate_user.id')
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey('trek_mate_trek.id')
    )

    rating = db.Column(db.Integer)
    comment = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

class TrekMateEquipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey('trek_mate_trek.id')
    )

    item_name = db.Column(db.String(100))
    quantity = db.Column(db.Integer)

    is_mandatory = db.Column(
        db.Boolean,
        default=True
    )

def create_admin():
    admin = TrekMateUser.query.filter_by(
        email='admin@trekmate.com'
    ).first()

    if not admin:
        admin = TrekMateUser(
            name='Admin',
            email='admin@trekmate.com',
            password_hash='admin123',
            role='Admin',
            phone='9999999999',
            city='Bhagalpur'
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin user created!")

@app.route('/')
def home():
    return render_template('index.html')


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        create_admin()

    app.run(debug=True)