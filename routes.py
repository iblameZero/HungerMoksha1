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
    
    # Get pending requests for this donor
    pending_requests = Donation.query.filter_by(donor_id=current_user.id, status='requested').order_by(Donation.requested_at.desc()).all()
    
    return render_template('donor_dashboard.html', donations=donations, pending_requests=pending_requests)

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
    
    # Get requested donations by this NGO
    requested_donations = Donation.query.filter_by(requested_by_ngo_id=ngo.id, status='requested').order_by(Donation.requested_at.desc()).all()
    
    # Get accepted donations by this NGO
    accepted_donations = Donation.query.filter_by(claimed_by_ngo_id=ngo.id).filter(
        Donation.status.in_(['accepted', 'completed'])
    ).order_by(Donation.claimed_at.desc()).all()
    
    return render_template('ngo_dashboard.html', ngo=ngo, available_donations=available_donations, 
                         requested_donations=requested_donations, accepted_donations=accepted_donations)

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

@app.route('/ngo/request/<int:donation_id>')
@login_required
def request_donation(donation_id):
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
    
    donation.status = 'requested'
    donation.requested_by_ngo_id = ngo.id
    donation.requested_at = datetime.utcnow()
    
    db.session.commit()
    
    flash(f'✅ Donation request sent! The donor will be notified and can accept or reject your request.', 'success')
    return redirect(url_for('ngo_dashboard'))

@app.route('/ngo/cancel_request/<int:donation_id>')
@login_required
def cancel_request(donation_id):
    if current_user.role != 'ngo':
        abort(403)
    
    ngo = NGO.query.filter_by(user_id=current_user.id).first()
    if not ngo or not ngo.verified:
        flash('NGO not found or not verified', 'danger')
        return redirect(url_for('ngo_dashboard'))
    
    donation = Donation.query.get_or_404(donation_id)
    if donation.status != 'requested' or donation.requested_by_ngo_id != ngo.id:
        flash('Cannot cancel this request', 'warning')
        return redirect(url_for('ngo_dashboard'))
    
    donation.status = 'available'
    donation.requested_by_ngo_id = None
    donation.requested_at = None
    
    db.session.commit()
    
    flash('✅ Donation request cancelled successfully', 'success')
    return redirect(url_for('ngo_dashboard'))

@app.route('/donor/accept_request/<int:donation_id>')
@login_required
def accept_request(donation_id):
    if current_user.role != 'donor':
        abort(403)
    
    donation = Donation.query.get_or_404(donation_id)
    if donation.donor_id != current_user.id or donation.status != 'requested':
        flash('Cannot accept this request', 'warning')
        return redirect(url_for('donor_dashboard'))
    
    donation.status = 'accepted'
    donation.claimed_by_ngo_id = donation.requested_by_ngo_id
    donation.claimed_at = datetime.utcnow()
    
    db.session.commit()
    
    flash(f'✅ Request accepted! {donation.requesting_ngo.name} will contact you for pickup.', 'success')
    return redirect(url_for('donor_dashboard'))

@app.route('/donor/reject_request/<int:donation_id>')
@login_required
def reject_request(donation_id):
    if current_user.role != 'donor':
        abort(403)
    
    donation = Donation.query.get_or_404(donation_id)
    if donation.donor_id != current_user.id or donation.status != 'requested':
        flash('Cannot reject this request', 'warning')
        return redirect(url_for('donor_dashboard'))
    
    donation.status = 'available'
    donation.requested_by_ngo_id = None
    donation.requested_at = None
    
    db.session.commit()
    
    flash('Request rejected. Donation is now available for other NGOs.', 'info')
    return redirect(url_for('donor_dashboard'))

@app.route('/donor/mark_completed/<int:donation_id>')
@login_required
def mark_completed(donation_id):
    if current_user.role != 'donor':
        abort(403)
    
    donation = Donation.query.get_or_404(donation_id)
    if donation.donor_id != current_user.id or donation.status != 'accepted':
        flash('Cannot mark this donation as completed', 'warning')
        return redirect(url_for('donor_dashboard'))
    
    donation.status = 'completed'
    donation.completed_at = datetime.utcnow()
    
    db.session.commit()
    
    flash('✅ Donation marked as completed! Thank you for helping fight hunger.', 'success')
    return redirect(url_for('donor_dashboard'))

@app.route('/donor/unaccept/<int:donation_id>')
@login_required
def unaccept_donation(donation_id):
    if current_user.role != 'donor':
        abort(403)
    
    donation = Donation.query.get_or_404(donation_id)
    if donation.donor_id != current_user.id or donation.status != 'accepted':
        flash('Cannot unaccept this donation', 'warning')
        return redirect(url_for('donor_dashboard'))
    
    donation.status = 'available'
    donation.claimed_by_ngo_id = None
    donation.claimed_at = None
    donation.requested_by_ngo_id = None
    donation.requested_at = None
    
    db.session.commit()
    
    flash('✅ Donation unaccepted and is now available for other NGOs.', 'success')
    return redirect(url_for('donor_dashboard'))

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

# Profile viewing routes
@app.route('/donor/profile/<int:donor_id>')
@login_required  
def view_donor_profile(donor_id):
    if current_user.role != 'ngo':
        abort(403)
    
    donor = User.query.get_or_404(donor_id)
    if donor.role != 'donor':
        abort(404)
    
    return render_template('donor_profile.html', donor=donor)

@app.route('/ngo/profile/<int:ngo_id>')
@login_required
def view_ngo_profile(ngo_id):
    if current_user.role != 'donor':
        abort(403)
    
    ngo = NGO.query.get_or_404(ngo_id)
    return render_template('ngo_profile.html', ngo=ngo)

# Profile update routes
@app.route('/profile/update', methods=['GET', 'POST'])
@login_required
def update_profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.phone = request.form.get('phone')
        current_user.address = request.form.get('address')
        
        if current_user.role == 'ngo' and current_user.ngo:
            ngo = current_user.ngo
            ngo.name = request.form.get('ngo_name')
            ngo.description = request.form.get('description')
            ngo.food_types_accepted = request.form.get('food_types_accepted')
        
        db.session.commit()
        flash('✅ Profile updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('update_profile.html')

# Detailed donation view
@app.route('/donation/<int:donation_id>')
@login_required
def view_donation(donation_id):
    donation = Donation.query.get_or_404(donation_id)
    
    # Check permissions - only the donor or involved NGO can view
    if (current_user.role == 'donor' and donation.donor_id != current_user.id) or \
       (current_user.role == 'ngo' and current_user.ngo and 
        donation.requested_by_ngo_id != current_user.ngo.id and 
        donation.claimed_by_ngo_id != current_user.ngo.id) or \
       (current_user.role == 'ngo' and not current_user.ngo):
        abort(403)
    
    return render_template('donation_details.html', donation=donation)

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