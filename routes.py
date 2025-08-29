from flask import render_template, redirect, url_for, flash, request, abort, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime, date
from app import app, db
from models import User, Donation, NGO
from forms import LoginForm, RegisterForm, DonationForm, NGORegistrationForm, ContactForm

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.full_name or user.username}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        flash('Invalid email or password', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        # Check if user already exists
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered', 'danger')
            return render_template('register.html', form=form)
        
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already taken', 'danger')
            return render_template('register.html', form=form)
        
        # Create new user
        user = User()
        user.username = form.username.data
        user.full_name = form.full_name.data
        user.email = form.email.data
        user.phone = form.phone.data
        user.role = form.role.data
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash(f'✅ Registration successful! Welcome to HungerMoksha, {user.full_name}! Please log in to get started.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'donor':
        return redirect(url_for('donor_dashboard'))
    elif current_user.role == 'ngo':
        return redirect(url_for('ngo_dashboard'))
    elif current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    else:
        flash('Invalid user role', 'danger')
        return redirect(url_for('index'))

@app.route('/donor/dashboard')
@login_required
def donor_dashboard():
    if current_user.role != 'donor':
        abort(403)
    
    donations = Donation.query.filter_by(donor_id=current_user.id).order_by(Donation.created_at.desc()).all()
    return render_template('donor_dashboard.html', donations=donations)

@app.route('/donor/donate', methods=['GET', 'POST'])
@login_required
def donate():
    if current_user.role != 'donor':
        abort(403)
    
    form = DonationForm()
    
    # Pre-fill donor information
    if not form.donor_name.data:
        form.donor_name.data = current_user.full_name or current_user.username
    if not form.donor_phone.data:
        form.donor_phone.data = current_user.phone
    
    if form.validate_on_submit():
        # Validate best before date is not in the past
        if form.best_before_date.data <= date.today():
            flash('Best before date must be in the future', 'danger')
            today_date = date.today().strftime('%B %d, %Y')
            return render_template('donate.html', form=form, today_date=today_date)
        
        donation = Donation()
        donation.donor_id = current_user.id
        donation.donor_name = form.donor_name.data
        donation.donor_phone = form.donor_phone.data
        donation.pickup_address = form.pickup_address.data
        
        # Set pickup time to tomorrow by default (can be customized later)
        from datetime import datetime, timedelta
        donation.pickup_time = datetime.now() + timedelta(days=1)
        
        # Handle location data
        if form.latitude.data and form.longitude.data:
            try:
                donation.latitude = float(form.latitude.data)
                donation.longitude = float(form.longitude.data)
            except ValueError:
                pass  # Skip if invalid coordinates
        
        # Enhanced food details
        donation.food_type = form.food_type.data
        donation.food_description = form.food_description.data or ""
        donation.quantity = form.quantity.data
        donation.quantity_unit = form.quantity_unit.data
        
        # Date handling - auto-generate today's date
        donation.donation_date = date.today()
        donation.best_before_date = form.best_before_date.data
        
        # Calculate expiry hours
        days_until_expiry = (donation.best_before_date - donation.donation_date).days
        donation.expiry_hours = days_until_expiry * 24
        
        donation.notes = form.notes.data or ""
        
        try:
            db.session.add(donation)
            db.session.commit()
            flash(f'✅ Food donation submitted successfully! Your {donation.food_type.replace("_", " ")} donation is now available for NGOs to claim.', 'success')
            return redirect(url_for('donor_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash('❌ Error submitting donation. Please try again.', 'danger')
            today_date = date.today().strftime('%B %d, %Y')
            return render_template('donate.html', form=form, today_date=today_date)
    
    # Pass today's date to the template
    today_date = date.today().strftime('%B %d, %Y')
    return render_template('donate.html', form=form, today_date=today_date)

@app.route('/ngo/dashboard')
@login_required
def ngo_dashboard():
    if current_user.role != 'ngo':
        abort(403)
    
    # Check if NGO profile exists and is verified
    ngo = NGO.query.filter_by(user_id=current_user.id).first()
    if not ngo:
        return redirect(url_for('ngo_register'))
    
    if not ngo.verified:
        flash('Your NGO registration is pending verification by admin.', 'warning')
        return render_template('ngo_dashboard.html', ngo=ngo, donations=[], pending_verification=True)
    
    # Get available donations (not expired)
    available_donations = Donation.query.filter_by(status='available').filter(
        Donation.best_before_date >= date.today()
    ).order_by(Donation.created_at.desc()).all()
    
    claimed_donations = Donation.query.filter_by(claimed_by_ngo_id=ngo.id).order_by(Donation.claimed_at.desc()).all()
    
    return render_template('ngo_dashboard.html', ngo=ngo, available_donations=available_donations, claimed_donations=claimed_donations)

@app.route('/ngo/register', methods=['GET', 'POST'])
@login_required
def ngo_register():
    if current_user.role != 'ngo':
        abort(403)
    
    # Check if NGO already registered
    existing_ngo = NGO.query.filter_by(user_id=current_user.id).first()
    if existing_ngo:
        return redirect(url_for('ngo_dashboard'))
    
    form = NGORegistrationForm()
    if form.validate_on_submit():
        ngo = NGO()
        ngo.user_id = current_user.id
        ngo.name = form.name.data
        ngo.registration_number = form.registration_number.data
        ngo.email = form.email.data
        ngo.phone = form.phone.data
        ngo.address = form.address.data
        
        # Handle location data
        if form.latitude.data and form.longitude.data:
            ngo.latitude = float(form.latitude.data)
            ngo.longitude = float(form.longitude.data)
        
        ngo.description = form.description.data
        ngo.food_types_accepted = form.food_types_accepted.data
        
        db.session.add(ngo)
        db.session.commit()
        
        flash(f'✅ NGO registration submitted successfully! {ngo.name} is now pending admin verification. You will be able to claim donations once verified.', 'success')
        return redirect(url_for('ngo_dashboard'))
    
    return render_template('ngo_register.html', form=form)

@app.route('/ngo/claim/<int:donation_id>')
@login_required
def claim_donation(donation_id):
    if current_user.role != 'ngo':
        abort(403)
    
    ngo = NGO.query.filter_by(user_id=current_user.id).first()
    if not ngo or not ngo.verified:
        flash('NGO not found or not verified', 'danger')
        return redirect(url_for('ngo_dashboard'))
    
    donation = Donation.query.get_or_404(donation_id)
    if donation.status != 'available':
        flash('Donation is no longer available', 'warning')
        return redirect(url_for('ngo_dashboard'))
    
    # Check if donation is expired
    if donation.is_expired():
        donation.status = 'expired'
        db.session.commit()
        flash('This donation has expired', 'warning')
        return redirect(url_for('ngo_dashboard'))
    
    donation.status = 'claimed'
    donation.claimed_by_ngo_id = ngo.id
    donation.claimed_at = datetime.utcnow()
    
    db.session.commit()
    
    flash(f'✅ Donation claimed successfully! Please contact {donation.donor_name} at {donation.donor_phone} to arrange pickup.', 'success')
    return redirect(url_for('ngo_dashboard'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        abort(403)
    
    pending_ngos = NGO.query.filter_by(verified=False).all()
    all_donations = Donation.query.order_by(Donation.created_at.desc()).all()
    all_users = User.query.order_by(User.created_at.desc()).all()
    
    return render_template('admin_dashboard.html', pending_ngos=pending_ngos, donations=all_donations, users=all_users)

@app.route('/admin/verify_ngo/<int:ngo_id>')
@login_required
def verify_ngo(ngo_id):
    if current_user.role != 'admin':
        abort(403)
    
    ngo = NGO.query.get_or_404(ngo_id)
    ngo.verified = True
    ngo.user.verified = True
    
    db.session.commit()
    
    flash(f'NGO {ngo.name} has been verified!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        # In a real application, you would send an email or save to database
        flash(f'✅ Thank you {form.name.data}! Your message has been sent successfully. We will get back to you within 24 hours.', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html', form=form)

# API endpoint for location detection
@app.route('/api/location', methods=['POST'])
def save_location():
    data = request.get_json()
    # This endpoint can be used by JavaScript to save GPS coordinates
    return jsonify({'status': 'success'})

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden_error(error):
    return render_template('403.html'), 403