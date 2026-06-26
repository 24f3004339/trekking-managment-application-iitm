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




def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'Admin':
            flash('Admin access required', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def staff_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') not in ['Admin', 'Staff']:
            flash('Staff access required', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function




@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role', 'User')
        phone = request.form.get('phone', '')
        age = request.form.get('age', '')
        city = request.form.get('city', '')

        existing_user = TrekMateUser.query.filter_by(trekmate_email=email).first()
        if existing_user:
            flash('Email already exists', 'danger')
            return redirect('/register')

        hashed_password = generate_password_hash(password)

        
        is_approved = False if role == 'Staff' else True

        user = TrekMateUser(
            trekmate_name=name,
            trekmate_email=email,
            trekmate_password_hash=hashed_password,
            trekmate_role=role,
            trekmate_phone=phone,
            trekmate_age=age if age else None,
            trekmate_city=city,
        )

        db.session.add(user)
        db.session.flush()

        if role == 'Staff':
            staff_profile = TrekMateStaffProfile(
                trekmate_user_id=user.trekmate_user_id,
                trekmate_experience_years=0,
                trekmate_specialization='New Staff Member',
                trekmate_status='Pending'
            )
            db.session.add(staff_profile)
            
            
            flash('Registration successful! Please contact admin for access approval.', 'info')
        else:
            flash(f'Registration successful! You can now login as {role}', 'success')

        db.session.commit()
        return redirect('/login')

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        selected_role = request.form.get('role')

        user = TrekMateUser.query.filter_by(trekmate_email=email).first()

        if user and check_password_hash(user.trekmate_password_hash, password):
            if user.trekmate_role == 'Staff':
                staff_profile = TrekMateStaffProfile.query.filter_by(
                    trekmate_user_id=user.trekmate_user_id
                ).first()

                if staff_profile.trekmate_status == 'Rejected':
                    flash('Your staff account has been rejected by admin. Please contact admin for further information.', 'danger')
                    return redirect('/login')

                if staff_profile and staff_profile.trekmate_status != 'Approved':
                    flash('Your staff account is awaiting admin approval.', 'warning')
                    return redirect('/login')
                
            if user.trekmate_is_blacklisted:
                flash('Your account has been blacklisted. Contact admin.', 'danger')
                return redirect('/login')

            if selected_role and selected_role != user.trekmate_role:
                flash(f'Role mismatch','danger')
                return redirect('/login')

            session['user_id'] = user.trekmate_user_id
            session['role'] = user.trekmate_role
            session['user_name'] = user.trekmate_name

            flash(f'Welcome back, {user.trekmate_name}!', 'success')

            if user.trekmate_role == 'Admin':
                return redirect('/admin')
            elif user.trekmate_role == 'Staff':
                return redirect('/staff')
            else:
                return redirect('/user')

        flash('Invalid Email or Password', 'danger')
        return redirect('/login')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect('/login')


#=========trekmate admin routes ==========

@app.route('/admin')
@admin_required
def admin_dashboard():
    total_treks = TrekMateTrek.query.count()
    total_users = TrekMateUser.query.filter_by(trekmate_role='User').count()
    total_staff = TrekMateUser.query.filter_by(trekmate_role='Staff').count()
    total_bookings = TrekMateBooking.query.count()
    pending_treks = TrekMateTrek.query.filter_by(trekmate_status='Pending').count()

    recent_bookings = TrekMateBooking.query.order_by(TrekMateBooking.trekmate_booking_date.desc()).limit(5).all()

    return render_template('admin/admin_dashboard.html',
                         total_treks=total_treks,
                         total_users=total_users,
                         total_staff=total_staff,
                         total_bookings=total_bookings,
                         pending_treks=pending_treks,
                         recent_bookings=recent_bookings)

@app.route('/admin/approve_staff/<int:user_id>')
@admin_required
def approve_staff(user_id):
    profile = TrekMateStaffProfile.query.filter_by(
        trekmate_user_id=user_id
    ).first_or_404()

    profile.trekmate_status = 'Approved'
    db.session.commit()

    flash('Staff approved successfully!', 'success')
    return redirect('/admin/view_staff')
@app.route('/admin/reject_staff/<int:user_id>')
@admin_required
def reject_staff(user_id):
    profile = TrekMateStaffProfile.query.filter_by(
        trekmate_user_id=user_id
    ).first_or_404()

    profile.trekmate_status = 'Rejected'
    db.session.commit()

    flash('Staff rejected!', 'warning')
    return redirect('/admin/view_staff')

@app.route('/admin/view_staff')
@admin_required
def view_staff():
    staff_users = TrekMateUser.query.filter_by(trekmate_role='Staff').all()
    staff_list = []
    for staff in staff_users:
        profile = TrekMateStaffProfile.query.filter_by(trekmate_user_id=staff.trekmate_user_id).first()
        staff_list.append({'user': staff, 'profile': profile})
    return render_template('admin/view_staff.html', staff_list=staff_list)


@app.route('/admin/remove_staff/<int:staff_id>')
@admin_required
def remove_staff(staff_id):
    staff = TrekMateUser.query.get_or_404(staff_id)

    if staff.trekmate_role == 'Staff':
        profile = TrekMateStaffProfile.query.filter_by(trekmate_user_id=staff_id).first()
        if profile:
            db.session.delete(profile)
        db.session.delete(staff)
        db.session.commit()
        flash('Staff member removed successfully', 'success')
    else:
        flash('User is not a staff member', 'danger')

    return redirect('/admin/view_staff')


@app.route('/admin/view_users')
@admin_required
def view_users():
    users = TrekMateUser.query.filter_by(trekmate_role='User').all()
    return render_template('admin/view_users.html', users=users)


@app.route('/admin/blacklist_user/<int:user_id>')
@admin_required
def blacklist_user(user_id):
    user = TrekMateUser.query.get_or_404(user_id)
    user.trekmate_is_blacklisted = True
    db.session.commit()
    flash(f'User {user.trekmate_name} has been blacklisted', 'warning')
    return redirect('/admin/view_users')


@app.route('/admin/unblacklist_user/<int:user_id>')
@admin_required
def unblacklist_user(user_id):
    user = TrekMateUser.query.get_or_404(user_id)
    user.trekmate_is_blacklisted = False
    db.session.commit()
    flash(f'User {user.trekmate_name} has been unblacklisted', 'success')
    return redirect('/admin/view_users')


@app.route('/admin/view_treks')
@admin_required
def view_treks():
    treks = TrekMateTrek.query.all()
    return render_template('admin/view_treks.html', treks=treks)


@app.route('/admin/add_trek', methods=['GET', 'POST'])
@admin_required
def add_trek():
    staff_profiles = TrekMateStaffProfile.query.filter_by(trekmate_status='Approved').all()
    staff_list = []
    for profile in staff_profiles:
        user = TrekMateUser.query.get(profile.trekmate_user_id)
        if user:
            staff_list.append({
                'profile_id': profile.trekmate_staff_id,
                'user_id': user.trekmate_user_id,
                'name': user.trekmate_name,
                'email': user.trekmate_email,
                'specialization': profile.trekmate_specialization,
                'experience': profile.trekmate_experience_years
            })

    if request.method == 'POST':
        try:
            name = request.form['name']
            description = request.form.get('description', '')
            location = request.form['location']
            difficulty = request.form['difficulty']
            duration = int(request.form['duration'])
            fee = int(request.form['fee'])
            staff_profile_id = request.form.get('staff_profile_id')
            total_slots = int(request.form['total_slots'])
            altitude_m = int(request.form.get('altitude_m', 0))
            start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d').date()

            staff_id_int = None
            if staff_profile_id and staff_profile_id != '':
                staff_id_int = int(staff_profile_id)

            trek = TrekMateTrek(
                trekmate_name=name,
                trekmate_description=description,
                trekmate_location=location,
                trekmate_difficulty=difficulty,
                trekmate_duration=duration,
                trekmate_fee=fee,
                trekmate_staff_id=staff_id_int,
                trekmate_total_slots=total_slots,
                trekmate_available_slots=total_slots,
                trekmate_altitude_m=altitude_m,
                trekmate_start_date=start_date,
                trekmate_end_date=end_date,
                trekmate_status='Open'
            )

            db.session.add(trek)
            db.session.commit()

            if staff_id_int:
                flash(f' Trek "{name}" added successfully with assigned staff!', 'success')
            else:
                flash(f' Trek "{name}" added successfully!', 'success')
            return redirect(url_for('view_treks'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error adding trek: {str(e)}', 'danger')
            return redirect(url_for('add_trek'))

    return render_template('admin/add_trek.html', staff_list=staff_list)


@app.route('/admin/edit_trek/<int:trek_id>', methods=['GET', 'POST'])
@admin_required
def edit_trek(trek_id):
    trek = TrekMateTrek.query.get_or_404(trek_id)

    staff_profiles = TrekMateStaffProfile.query.filter_by(trekmate_status='Approved').all()
    staff_list = []
    for profile in staff_profiles:
        user = TrekMateUser.query.get(profile.trekmate_user_id)
        if user:
            staff_list.append({
                'profile_id': profile.trekmate_staff_id,
                'user_id': user.trekmate_user_id,
                'name': user.trekmate_name,
                'email': user.trekmate_email,
                'specialization': profile.trekmate_specialization,
                'experience': profile.trekmate_experience_years
            })

    if request.method == 'POST':
        try:
            trek.trekmate_name = request.form['name']
            trek.trekmate_description = request.form.get('description', '')
            trek.trekmate_location = request.form['location']
            trek.trekmate_difficulty = request.form['difficulty']
            trek.trekmate_duration = int(request.form['duration'])
            trek.trekmate_fee = int(request.form['fee'])
            trek.trekmate_total_slots = int(request.form['total_slots'])
            trek.trekmate_altitude_m = int(request.form.get('altitude_m', 0))
            trek.trekmate_start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
            trek.trekmate_end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d').date()
            trek.trekmate_status = request.form['status']

            staff_profile_id = request.form.get('staff_profile_id')
            if staff_profile_id and staff_profile_id != '':
                trek.trekmate_staff_id = int(staff_profile_id)
            else:
                trek.trekmate_staff_id = None

            db.session.commit()
            flash('Trek updated successfully!', 'success')
            return redirect(url_for('view_treks'))

        except Exception as e:
            db.session.rollback()
            flash(f' Error updating trek: {str(e)}', 'danger')
            return redirect(url_for('edit_trek', trek_id=trek_id))

    return render_template('admin/edit_trek.html', trek=trek, staff_list=staff_list)


@app.route('/admin/delete_trek/<int:trek_id>')
@admin_required
def delete_trek(trek_id):
    try:
        trek = TrekMateTrek.query.get_or_404(trek_id)
        trek_name = trek.trekmate_name
        db.session.delete(trek)
        db.session.commit()
        flash(f'Trek "{trek_name}" deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting trek: {str(e)}', 'danger')

    return redirect(url_for('view_treks'))


@app.route('/admin/view_bookings')
@admin_required
def view_bookings():
    bookings = TrekMateBooking.query.order_by(TrekMateBooking.trekmate_booking_date.desc()).all()
    return render_template('admin/view_bookings.html', bookings=bookings)


@app.route('/admin/search')
@admin_required
def admin_search():
    query = request.args.get('q', '')
    search_type = request.args.get('type', 'treks')

    if search_type == 'treks':
        results = TrekMateTrek.query.filter(
            (TrekMateTrek.trekmate_name.contains(query)) |
            (TrekMateTrek.trekmate_location.contains(query))
        ).all()
    elif search_type == 'users':
        results = TrekMateUser.query.filter(
            (TrekMateUser.trekmate_name.contains(query)) |
            (TrekMateUser.trekmate_email.contains(query))
        ).filter_by(trekmate_role='User').all()
    else:
        results = TrekMateUser.query.join(
            TrekMateStaffProfile, TrekMateUser.trekmate_user_id == TrekMateStaffProfile.trekmate_user_id
        ).filter(
            (TrekMateUser.trekmate_name.contains(query)) |
            (TrekMateUser.trekmate_email.contains(query))
        ).filter(
            TrekMateUser.trekmate_role == 'Staff',
            TrekMateStaffProfile.trekmate_status == 'Approved'
        ).all()

    return render_template('admin/search_results.html', results=results, query=query, type=search_type)


@app.route('/admin/blacklist_staff/<int:staff_id>')
@admin_required
def blacklist_staff(staff_id):
    staff = TrekMateUser.query.get_or_404(staff_id)
    if staff.trekmate_role == 'Staff':
        staff.trekmate_is_blacklisted = True
        db.session.commit()
        flash(f'Staff member {staff.trekmate_name} has been blacklisted', 'warning')
    else:
        flash('User is not a staff member', 'danger')
    return redirect('/admin/view_staff')


@app.route('/admin/unblacklist_staff/<int:staff_id>')
@admin_required
def unblacklist_staff(staff_id):
    staff = TrekMateUser.query.get_or_404(staff_id)
    if staff.trekmate_role == 'Staff':
        staff.trekmate_is_blacklisted = False
        db.session.commit()
        flash(f'Staff member {staff.trekmate_name} has been unblacklisted', 'success')
    else:
        flash('User is not a staff member', 'danger')
    return redirect('/admin/view_staff')


# ==================== Trekmate Staff Routes ====================

@app.route('/staff')
@staff_required
def staff_dashboard():
    user_id = session['user_id']
    staff_profile = TrekMateStaffProfile.query.filter_by(trekmate_user_id=user_id).first()

    if not staff_profile:
        flash('Staff profile not found', 'danger')
        return redirect('/logout')

    assigned_treks = TrekMateTrek.query.filter_by(trekmate_staff_id=staff_profile.trekmate_staff_id).all()

    total_treks = len(assigned_treks)
    total_registered = 0
    for trek in assigned_treks:
        total_registered += TrekMateBooking.query.filter_by(trekmate_trek_id=trek.trekmate_trek_id).count()

    return render_template('staff/staff_dashboard.html',
                         assigned_treks=assigned_treks,
                         total_treks=total_treks,
                         total_registered=total_registered)


@app.route('/staff/treks')
@staff_required
def staff_treks():
    user_id = session['user_id']
    staff_profile = TrekMateStaffProfile.query.filter_by(trekmate_user_id=user_id).first()
    assigned_treks = TrekMateTrek.query.filter_by(trekmate_staff_id=staff_profile.trekmate_staff_id).all()
    return render_template('staff/staff_treks.html', treks=assigned_treks)


@app.route('/staff/manage_trek/<int:trek_id>', methods=['GET', 'POST'])
@staff_required
def manage_trek(trek_id):
    user_id = session['user_id']
    staff_profile = TrekMateStaffProfile.query.filter_by(trekmate_user_id=user_id).first()
    trek = TrekMateTrek.query.get_or_404(trek_id)

    if trek.trekmate_staff_id != staff_profile.trekmate_staff_id:
        flash('You are not authorized to manage this trek', 'danger')
        return redirect('/staff')

    if request.method == 'POST':
        trek.trekmate_available_slots = int(request.form['available_slots'])
        trek.trekmate_status = request.form['status']
        db.session.commit()
        flash('Trek updated successfully', 'success')
        return redirect('/staff/treks')

    return render_template('staff/manage_trek.html', trek=trek)

@app.route('/staff/profile', methods=['GET', 'POST'])
@staff_required
def staff_profile():
    user_id = session['user_id']
    user = TrekMateUser.query.get(user_id)
    profile = TrekMateStaffProfile.query.filter_by(trekmate_user_id=user_id).first()
    
    if request.method == 'POST':
        user.trekmate_name = request.form['name']
        user.trekmate_phone = request.form['phone']
        user.trekmate_age = request.form.get('age')
        user.trekmate_city = request.form['city']
        
        # Optional: Allow staff to update experience and specialization
        if profile:
            profile.trekmate_experience_years = request.form.get('experience_years', 0)
            profile.trekmate_specialization = request.form.get('specialization', '')
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('staff_profile'))
    
    return render_template('staff/staff_profile.html', user=user, profile=profile)

@app.route('/staff/trek_participants/<int:trek_id>')
@staff_required
def trek_participants(trek_id):
    trek = TrekMateTrek.query.get_or_404(trek_id)
    bookings = TrekMateBooking.query.filter_by(trekmate_trek_id=trek_id, trekmate_status='Booked').all()
    return render_template('staff/trek_participants.html', trek=trek, bookings=bookings)


@app.route('/staff/mark_completed/<int:trek_id>')
@staff_required
def mark_completed(trek_id):
    trek = TrekMateTrek.query.get_or_404(trek_id)
    trek.trekmate_status = 'Completed'

    for booking in trek.bookings:
        if booking.trekmate_status == 'Booked':
            booking.trekmate_status = 'Completed'
            booking.trekmate_completed_at = datetime.utcnow()

    db.session.commit()
    flash('Trek marked as completed', 'success')
    return redirect('/staff/treks')


# ==================== Trekmate User Routes ====================

@app.route('/user')
@login_required
def user_dashboard():
    if session.get('role') != 'User':
        return redirect('/login')

    user_id = session['user_id']
    user = TrekMateUser.query.get(user_id)

    if user.trekmate_is_blacklisted:
        session.clear()
        flash('Your account has been blacklisted', 'danger')
        return redirect('/login')

    available_treks = TrekMateTrek.query.filter(
        TrekMateTrek.trekmate_status.in_(['Approved', 'Open']),
        TrekMateTrek.trekmate_available_slots > 0
    ).all()

    my_bookings = TrekMateBooking.query.filter_by(trekmate_user_id=user_id).order_by(TrekMateBooking.trekmate_booking_date.desc()).all()

    return render_template('user/user_dashboard.html',
                         available_treks=available_treks,
                         my_bookings=my_bookings,
                         user=user)


@app.route('/user/treks')
@login_required
def user_treks():
    difficulty = request.args.get('difficulty', '')
    location = request.args.get('location', '')

    query = TrekMateTrek.query.filter(
        TrekMateTrek.trekmate_status.in_(['Approved', 'Open']),
        TrekMateTrek.trekmate_available_slots > 0
    )

    if difficulty:
        query = query.filter_by(trekmate_difficulty=difficulty)
    if location:
        query = query.filter(TrekMateTrek.trekmate_location.contains(location))

    treks = query.all()
    return render_template('user/user_treks.html', treks=treks)


@app.route('/user/book_trek/<int:trek_id>', methods=['POST'])
@login_required
def book_trek(trek_id):
    user_id = session['user_id']
    user = TrekMateUser.query.get(user_id)

    if user.trekmate_is_blacklisted:
        flash('You are blacklisted and cannot book treks', 'danger')
        return redirect('/user')

    trek = TrekMateTrek.query.get_or_404(trek_id)
    participants = int(request.form.get('participants', 1))

    if trek.trekmate_status not in ['Approved', 'Open']:
        flash('This trek is not available for booking', 'danger')
        return redirect('/user')

    if trek.trekmate_available_slots < participants:
        flash('Not enough slots available', 'danger')
        return redirect('/user')

    existing_booking = TrekMateBooking.query.filter_by(
        trekmate_user_id=user_id, trekmate_trek_id=trek_id, trekmate_status='Booked'
    ).first()

    if existing_booking:
        flash('You have already booked this trek', 'warning')
        return redirect('/user')

    booking = TrekMateBooking(
        trekmate_user_id=user_id,
        trekmate_trek_id=trek_id,
        trekmate_participants=participants,
        trekmate_special_notes=request.form.get('special_notes', '')
    )

    trek.trekmate_available_slots -= participants
    db.session.add(booking)
    db.session.commit()

    flash(f'Trek "{trek.trekmate_name}" booked successfully!', 'success')
    return redirect('/user')


@app.route('/user/cancel_booking/<int:booking_id>')
@login_required
def cancel_booking(booking_id):
    user_id = session['user_id']
    booking = TrekMateBooking.query.get_or_404(booking_id)

    if booking.trekmate_user_id != user_id:
        flash('Unauthorized', 'danger')
        return redirect('/user')

    if booking.trekmate_status == 'Booked':
        trek = TrekMateTrek.query.get(booking.trekmate_trek_id)
        trek.trekmate_available_slots += booking.trekmate_participants
        booking.trekmate_status = 'Cancelled'
        booking.trekmate_cancelled_at = datetime.utcnow()
        db.session.commit()
        flash('Booking cancelled successfully', 'success')
    else:
        flash('Cannot cancel this booking', 'danger')

    return redirect('/user')


@app.route('/user/my_bookings')
@login_required
def my_bookings():
    user_id = session['user_id']
    bookings = TrekMateBooking.query.filter_by(trekmate_user_id=user_id).order_by(TrekMateBooking.trekmate_booking_date.desc()).all()
    return render_template('user/my_bookings.html', bookings=bookings)


@app.route('/user/profile', methods=['GET', 'POST'])
@login_required
def user_profile():
    user_id = session['user_id']
    user = TrekMateUser.query.get(user_id)

    if request.method == 'POST':
        user.trekmate_name = request.form['name']
        user.trekmate_phone = request.form['phone']
        user.trekmate_age = request.form.get('age')
        user.trekmate_city = request.form['city']
        db.session.commit()
        flash('Profile updated successfully', 'success')
        return redirect('/user/profile')

    return render_template('user/user_profile.html', user=user)


# ==================== Database Initialization ====================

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