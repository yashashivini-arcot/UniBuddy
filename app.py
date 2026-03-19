from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Event, VenueRequest, EquipmentRequest, LibraryRequest, TherapistAppointment, Venue, Equipment, EventReport

app = Flask(__name__)
# Configurations
app.config['SECRET_KEY'] = 'supersecretkey123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///crms.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --------- Routes ---------

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')

        user = User.query.filter_by(username=username, role=role).first()

        # Auto-registration for demo purposes
        if not user and role in ['Student', 'Coordinator']:
            hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
            user = User(username=username, password=hashed_pw, role=role, name=username, department='Demo')
            db.session.add(user)
            db.session.commit()

        if user and check_password_hash(user.password, password):
            login_user(user)
            if role == 'Student':
                return redirect(url_for('student_dashboard'))
            elif role == 'Coordinator':
                return redirect(url_for('coordinator_dashboard'))
            elif role == 'Admin':
                return redirect(url_for('admin_dashboard'))
        else:
            flash('Login Failed. Check your credentials.')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    # Since there wasn't a strong registration flow in original files,
    # we will implement a basic user registration form if needed or reuse login page.
    # We will assume users can be added by admin or we can provide a small route to seed.
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        name = request.form.get('name')
        department = request.form.get('department')
        hashed_pw = generate_password_hash(password, method='sha256')

        new_user = User(username=username, password=hashed_pw, role=role, name=name, department=department)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('login.html') # For simplicity, a seed endpoint or separate page

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/feature/<path:feature_id>')
@login_required
def placeholder_feature(feature_id):
    features = {
        'guidelines': {'title': 'Booking Guidelines', 'desc': '1. Book 2 days in advance. 2. Clean up after use.'},
        'announcements': {'title': 'Important Announcements', 'desc': 'No new announcements at this time.'},
        'support': {'title': 'Support & Help', 'desc': 'Please email support@unibuddy.edu for assistance.'},
        'reports': {'title': 'Event Reports', 'desc': 'Submit your post-event reports here (Coming Soon).'},
        'guest-requests': {'title': 'Guest Requests', 'desc': 'Form for external speakers (Coming Soon).'},
        'coord-announcements': {'title': 'Create Announcement', 'desc': 'Tool to broadcast to students (Coming Soon).'},
        'booking-rules': {'title': 'Booking Rules', 'desc': 'Configure system wide booking rules here (Coming Soon).'},
        'sys-announcements': {'title': 'System Announcements', 'desc': 'Push global alerts to all users (Coming Soon).'},
        'logs': {'title': 'Reports & Logs', 'desc': 'System audit logs will appear here (Coming Soon).'},
        'maintenance': {'title': 'Maintenance Mode', 'desc': 'Toggle system maintenance state here (Coming Soon).'}
    }
    data = features.get(feature_id, {'title': 'Under Construction', 'desc': 'This feature is being built.'})
    return render_template('feature.html', title=data['title'], description=data['desc'])

# -------- Student Routes --------

@app.route('/student/faqs')
@login_required
def student_faqs():
    if current_user.role != 'Student':
        return redirect(url_for('login'))
    return render_template('faqs.html')

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'Student':
        return redirect(url_for('login'))
    return render_template('student-dashboard.html')

@app.route('/student/venue-overview')
@login_required
def venue_overview():
    return render_template('venue-overview.html')

@app.route('/student/equipment-overview')
@login_required
def equipment_overview():
    return render_template('equipment-overview.html')

@app.route('/student/library-overview')
@login_required
def library_overview():
    return render_template('library-overview.html')

@app.route('/student/misc')
@login_required
def misc_student():
    if current_user.role != 'Student':
        return redirect(url_for('login'))
    return render_template('misc-student.html')

@app.route('/student/booking-guidelines')
@login_required
def booking_guidelines():
    if current_user.role != 'Student':
        return redirect(url_for('login'))
    return render_template('booking-guidelines.html')

@app.route('/student/requests-status')
@login_required
def student_requests_status():
    if current_user.role != 'Student' and current_user.role != 'Coordinator':
        return redirect(url_for('login'))
    
    venue_requests = VenueRequest.query.filter_by(user_id=current_user.id).all()
    equipment_requests = EquipmentRequest.query.filter_by(user_id=current_user.id).all()
    library_requests = LibraryRequest.query.filter_by(user_id=current_user.id).all()
    appointments = TherapistAppointment.query.filter_by(student_id=current_user.id).all()

    return render_template('student-requests-status.html', 
                            venue_requests=venue_requests,
                            equipment_requests=equipment_requests,
                            library_requests=library_requests,
                            appointments=appointments)

@app.route('/coordinator/misc')
@login_required
def coordinator_misc():
    if current_user.role != 'Coordinator':
        return redirect(url_for('login'))
    return render_template('coordinator-misc.html')

@app.route('/student/equipment-request', methods=['GET', 'POST'])
@login_required
def submit_equipment_request():
    if current_user.role != 'Student' and current_user.role != 'Coordinator':
        return redirect(url_for('login'))
    if request.method == 'POST':
        equipment_type = request.form.get('equipment_name')
        if equipment_type == "Other":
            equipment_type = request.form.get('other_equipment')
        quantity = request.form.get('quantity')
        req_date_str = request.form.get('required_date')
        purpose = request.form.get('purpose')
        
        from datetime import datetime
        try:
            req_date = datetime.strptime(req_date_str, '%Y-%m-%d').date() if req_date_str else None
        except:
            req_date = None
            
        qty = int(quantity) if quantity else 1
        
        # Check stock availability
        equipment = Equipment.query.filter_by(name=equipment_type).first()
        if equipment and qty > equipment.total_quantity:
            flash(f"Insufficient stock. Only {equipment.total_quantity} units available.")
            if current_user.role == 'Student':
                return redirect(url_for('student_dashboard'))
            else:
                return redirect(url_for('coordinator_dashboard'))

        new_req = EquipmentRequest(
            user_id=current_user.id,
            equipment_type=equipment_type,
            quantity=qty,
            required_date=req_date,
            purpose=purpose
        )
        db.session.add(new_req)
        db.session.commit()

        flash("Equipment request submitted successfully!")
        if current_user.role == 'Student':
            return redirect(url_for('student_dashboard'))
        else:
            return redirect(url_for('coordinator_dashboard'))
    equipments = Equipment.query.all()
    return render_template('equipment-form.html', equipments=equipments)

@app.route('/student/library-request', methods=['GET', 'POST'])
@login_required
def submit_library_request():
    if current_user.role not in ['Student', 'Coordinator']:
        return redirect(url_for('login'))
    if request.method == 'POST':
        book_title = request.form.get('book_title')
        from_date_str = request.form.get('from_date')
        
        from datetime import datetime
        try:
            borrow_date = datetime.strptime(from_date_str, '%Y-%m-%d').date() if from_date_str else None
        except:
            borrow_date = None

        new_req = LibraryRequest(
            user_id=current_user.id,
            book_title=book_title,
            author="Unknown", # Placeholder since author wasn't in form directly
            borrow_date=borrow_date
        )
        db.session.add(new_req)
        db.session.commit()

        flash("Library request submitted successfully!")
        if current_user.role == 'Student':
            return redirect(url_for('student_dashboard'))
        else:
            return redirect(url_for('coordinator_dashboard'))
    return render_template('library-booking-form.html')

@app.route('/student/venue-request', methods=['GET', 'POST'])
@login_required
def submit_venue_request():
    if request.method == 'POST':
        event_name = request.form.get('event_name')
        event_type = request.form.get('event_type')
        organizing_body = request.form.get('organizing_body')
        venue_name = request.form.get('venue_name')
        if venue_name == "Other":
            venue_name = request.form.get('other_venue')
        event_date = request.form.get('event_date')
        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')
        requirements = request.form.get('requirements')
        
        from datetime import datetime
        try:
            d_obj = datetime.strptime(event_date, '%Y-%m-%d').date() if event_date else None
            st_obj = datetime.strptime(start_time, '%H:%M').time() if start_time else None
            et_obj = datetime.strptime(end_time, '%H:%M').time() if end_time else None
        except:
            d_obj, st_obj, et_obj = None, None, None

        req = VenueRequest(
            user_id=current_user.id,
            event_name=event_name,
            event_type=event_type,
            organizing_body=organizing_body,
            event_date=d_obj,
            start_time=st_obj,
            end_time=et_obj,
            venue=venue_name,
            requirements=requirements
        )
        db.session.add(req)
        db.session.commit()
        flash("Venue request submitted successfully!")
        if current_user.role == 'Student':
            return redirect(url_for('student_dashboard'))
        else:
            return redirect(url_for('coordinator_dashboard'))
    venues = Venue.query.all()
    return render_template('student-form.html', venues=venues)

@app.route('/therapist-appointment', methods=['GET', 'POST'])
@login_required
def therapist_appointment():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        date_str = request.form.get('date')
        time_str = request.form.get('time')
        mode = request.form.get('mode')
        reason = request.form.get('reason')

        from datetime import datetime
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
            time_obj = datetime.strptime(time_str, '%H:%M').time()
        except:
            date_obj = None
            time_obj = None

        new_appt = TherapistAppointment(
            student_id=current_user.id,
            name=name, email=email,
            preferred_date=date_obj,
            preferred_time=time_obj,
            mode=mode, reason=reason
        )
        db.session.add(new_appt)
        db.session.commit()
        return redirect(url_for('student_dashboard'))
    return render_template('therapist-appointment.html')


# -------- Coordinator Routes --------

@app.route('/coordinator/dashboard')
@login_required
def coordinator_dashboard():
    if current_user.role != 'Coordinator':
        return redirect(url_for('login'))
    return render_template('coordinator-dashboard.html')

@app.route('/coordinator/venue-overview')
@login_required
def coordinator_venue_overview():
    if current_user.role != 'Coordinator':
        return redirect(url_for('login'))
    return render_template('venue-overview-coordinator.html')

@app.route('/coordinator/events', methods=['GET', 'POST'])
@login_required
def coordinator_events():
    if current_user.role != 'Coordinator':
        return redirect(url_for('login'))
    
    # Form POST is handled by submit_venue_request now
    venues = Venue.query.all()
    return render_template('coordinator-form.html', venues=venues)

@app.route('/coordinator/event-reports', methods=['GET', 'POST'])
@login_required
def coordinator_event_reports():
    if current_user.role != 'Coordinator':
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        event_name = request.form.get('event_name')
        venue = request.form.get('venue')
        event_date_str = request.form.get('event_date')
        organizer = request.form.get('organizer')
        drive_link = request.form.get('drive_link')
        
        from datetime import datetime
        try:
            event_date = datetime.strptime(event_date_str, '%Y-%m-%d').date() if event_date_str else None
        except:
            event_date = None
            
        new_report = EventReport(
            coordinator_id=current_user.id,
            event_name=event_name,
            venue=venue,
            event_date=event_date,
            organizer=organizer,
            drive_link=drive_link
        )
        db.session.add(new_report)
        db.session.commit()
        flash("Event report submitted successfully!")
        return redirect(url_for('coordinator_event_reports'))
        
    reports = EventReport.query.order_by(EventReport.created_at.desc()).all()
    return render_template('coordinator-event-reports.html', reports=reports)

# -------- Admin Routes --------

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    return render_template('admin-dashboard.html')

@app.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    users = User.query.all()
    return render_template('admin-users.html', users=users)

@app.route('/admin/appointments')
@login_required
def admin_appointments():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    appointments = TherapistAppointment.query.filter(TherapistAppointment.status != 'Rejected').order_by(TherapistAppointment.created_at.desc()).all()
    return render_template('admin-appointments.html', appointments=appointments)

@app.route('/admin/rejected-requests')
@login_required
def admin_rejected_requests():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
        
    # Gather all rejected requests
    venue_rejected = VenueRequest.query.filter_by(status='Rejected').order_by(VenueRequest.created_at.desc()).all()
    equipment_rejected = EquipmentRequest.query.filter_by(status='Rejected').order_by(EquipmentRequest.created_at.desc()).all()
    library_rejected = LibraryRequest.query.filter_by(status='Rejected').order_by(LibraryRequest.created_at.desc()).all()
    appointment_rejected = TherapistAppointment.query.filter_by(status='Rejected').order_by(TherapistAppointment.created_at.desc()).all()

    # Pre-fetch user profiles for venue requests
    for req in venue_rejected:
        req.requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None

    # Pre-fetch user profiles for equipment requests
    for req in equipment_rejected:
        req.requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None

    # Pre-fetch user profiles for library requests
    for req in library_rejected:
        req.requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None

    return render_template(
        'admin-rejected-requests.html',
        venue_rejected=venue_rejected,
        equipment_rejected=equipment_rejected,
        library_rejected=library_rejected,
        appointment_rejected=appointment_rejected
    )

@app.route('/admin/update-request/<req_type>/<int:req_id>/<action>', methods=['POST'])
@login_required
def admin_update_request(req_type, req_id, action):
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
        
    if action not in ['Approve', 'Reject', 'Return']:
        return redirect(url_for('admin_dashboard'))

    if req_type == 'venue':
        req_obj = VenueRequest.query.get(req_id)
        redirect_route = 'admin_venue_requests'
    elif req_type == 'equipment':
        req_obj = EquipmentRequest.query.get(req_id)
        redirect_route = 'admin_equipment_requests'
    elif req_type == 'library':
        req_obj = LibraryRequest.query.get(req_id)
        redirect_route = 'admin_library_requests'
    elif req_type == 'appointment':
        req_obj = TherapistAppointment.query.get(req_id)
        redirect_route = 'admin_appointments'
    else:
        req_obj = None
        redirect_route = 'admin_dashboard'

    if req_obj:
        if req_type == 'equipment':
            equipment = Equipment.query.filter_by(name=req_obj.equipment_type).first()
            
            if action == 'Return':
                if req_obj.status == 'Approved' and not getattr(req_obj, 'is_returned', False):
                    if equipment:
                        equipment.total_quantity += req_obj.quantity
                        req_obj.is_returned = True
                        db.session.commit()
                        flash(f"Equipment returned successfully. Stock restored by {req_obj.quantity}.")
                    else:
                        flash("Error: Equipment record not found.")
                return redirect(url_for(redirect_route))
            
            if action == 'Approve':
                if req_obj.status == 'Approved':
                    flash("Request is already approved.")
                    return redirect(url_for(redirect_route))
                
                if equipment:
                    if equipment.total_quantity >= req_obj.quantity:
                        equipment.total_quantity -= req_obj.quantity
                    else:
                        flash(f"Approval failed: Insufficient stock. Only {equipment.total_quantity} units available.")
                        return redirect(url_for(redirect_route))
            
            if action == 'Reject' and req_obj.status == 'Approved':
                # Return stock if an approved request is being rejected
                if not getattr(req_obj, 'is_returned', False):
                    if equipment:
                        equipment.total_quantity += req_obj.quantity
                else:
                    flash("Note: Equipment was already returned, stock remains restored.")

        # Update status
        req_obj.status = 'Approved' if action == 'Approve' else 'Rejected'
        if action == 'Reject':
            reason = request.form.get('rejection_reason')
            if hasattr(req_obj, 'rejection_reason'):
                req_obj.rejection_reason = reason
        db.session.commit()
        
    return redirect(url_for(redirect_route))

# -------- CRUD Routes for Resources --------

@app.route('/admin/equipment/add', methods=['POST'])
@login_required
def admin_add_equipment():
    if current_user.role != 'Admin': return redirect(url_for('login'))
    name = request.form.get('name')
    qty = int(request.form.get('quantity', 0))
    if name:
        new_eq = Equipment(name=name, total_quantity=qty, initial_quantity=qty)
        db.session.add(new_eq)
        db.session.commit()
        flash(f"Equipment '{name}' added successfully.")
    return redirect(url_for('admin_manage_equipment'))

@app.route('/admin/equipment/edit/<int:eq_id>', methods=['POST'])
@login_required
def admin_edit_equipment(eq_id):
    if current_user.role != 'Admin': return redirect(url_for('login'))
    eq = Equipment.query.get(eq_id)
    if eq:
        old_init = eq.initial_quantity
        new_init = int(request.form.get('initial_quantity', old_init))
        # Update total_quantity (available) by the difference in initial_quantity
        diff = new_init - old_init
        eq.name = request.form.get('name', eq.name)
        eq.initial_quantity = new_init
        eq.total_quantity += diff
        db.session.commit()
        flash(f"Equipment updated successfully (Stock adjusted by {diff}).")
    return redirect(url_for('admin_manage_equipment'))

@app.route('/admin/equipment/delete/<int:eq_id>', methods=['POST'])
@login_required
def admin_delete_equipment(eq_id):
    if current_user.role != 'Admin': return redirect(url_for('login'))
    eq = Equipment.query.get(eq_id)
    if eq:
        db.session.delete(eq)
        db.session.commit()
        flash("Equipment deleted.")
    return redirect(url_for('admin_manage_equipment'))

@app.route('/admin/venue/add', methods=['POST'])
@login_required
def admin_add_venue():
    if current_user.role != 'Admin': return redirect(url_for('login'))
    name = request.form.get('name')
    category = request.form.get('category')
    capacity = int(request.form.get('capacity', 0))
    if name:
        new_v = Venue(name=name, category=category, capacity=capacity)
        db.session.add(new_v)
        db.session.commit()
        flash(f"Venue '{name}' added successfully.")
    return redirect(url_for('admin_manage_venues'))

@app.route('/admin/venue/edit/<int:v_id>', methods=['POST'])
@login_required
def admin_edit_venue(v_id):
    if current_user.role != 'Admin': return redirect(url_for('login'))
    v = Venue.query.get(v_id)
    if v:
        v.name = request.form.get('name', v.name)
        v.category = request.form.get('category', v.category)
        v.capacity = int(request.form.get('capacity', v.capacity))
        db.session.commit()
        flash("Venue updated successfully.")
    return redirect(url_for('admin_manage_venues'))

@app.route('/admin/venue/delete/<int:v_id>', methods=['POST'])
@login_required
def admin_delete_venue(v_id):
    if current_user.role != 'Admin': return redirect(url_for('login'))
    v = Venue.query.get(v_id)
    if v:
        db.session.delete(v)
        db.session.commit()
        flash("Venue deleted.")
    return redirect(url_for('admin_manage_venues'))

@app.route('/admin/venue-requests')
@login_required
def admin_venue_requests():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    requests = VenueRequest.query.filter(VenueRequest.status != 'Rejected').order_by(VenueRequest.created_at.desc()).all()
    for req in requests:
        req.requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None
    return render_template('admin-venue-requests.html', requests=requests)

@app.route('/admin/equipment-requests')
@login_required
def admin_equipment_requests():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    requests = EquipmentRequest.query.filter(EquipmentRequest.status != 'Rejected').order_by(EquipmentRequest.created_at.desc()).all()
    for req in requests:
        req.requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None
    return render_template('admin-equipment-requests.html', requests=requests)

@app.route('/admin/library-requests')
@login_required
def admin_library_requests():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    requests = LibraryRequest.query.filter(LibraryRequest.status != 'Rejected').order_by(LibraryRequest.created_at.desc()).all()
    for req in requests:
        req.requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None
    return render_template('admin-library-requests.html', requests=requests)

@app.route('/admin/event-reports')
@login_required
def admin_event_reports():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    reports = EventReport.query.order_by(EventReport.created_at.desc()).all()
    return render_template('admin-event-reports.html', reports=reports)

@app.route('/admin/manage-venues')
@login_required
def admin_manage_venues():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
        
    requests = VenueRequest.query.filter(VenueRequest.status.in_(['Approved', 'Pending'])).all()
    # Format for JSON: {"MonthName": {DayNumber: True(conflict) or False}} and a list for the sidebar
    venue_data = {}
    db_venue_names = {v.name for v in Venue.query.all()}
    
    for req in requests:
        if req.event_date:
            month_name = req.event_date.strftime('%B')
            day = req.event_date.day
            
            is_custom = req.venue not in db_venue_names
            venue_id = "Other" if is_custom else req.venue
            
            if venue_id not in venue_data:
                venue_data[venue_id] = {'calendar': {}, 'events': []}
            
            if month_name not in venue_data[venue_id]['calendar']:
                venue_data[venue_id]['calendar'][month_name] = {}
                
            # If there's already an event on this day, mark it as a conflict
            if day in venue_data[venue_id]['calendar'][month_name]:
                venue_data[venue_id]['calendar'][month_name][day] = True
            else:
                venue_data[venue_id]['calendar'][month_name][day] = False
                
            time_str = f"{req.start_time.strftime('%H:%M')}–{req.end_time.strftime('%H:%M')}" if req.start_time and req.end_time else "All Day"
            requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None
            requester_str = f" - {requester.name} ({requester.role})" if requester else ""
            
            display_title = req.event_name
            if is_custom:
                display_title += f" [{req.venue}]"
            
            venue_data[venue_id]['events'].append({
                'month': month_name,
                'date': f"{day} {month_name[:3]}",
                'title': display_title + requester_str,
                'time': time_str,
                'conflict': venue_data[venue_id]['calendar'][month_name][day]
            })
            
    venues = Venue.query.all()
    return render_template('admin-manage-venues.html', venue_data=venue_data, venues=venues)

@app.route('/admin/manage-equipment')
@login_required
def admin_manage_equipment():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
        
    requests = EquipmentRequest.query.filter(EquipmentRequest.status.in_(['Approved', 'Pending'])).all()
    # Format: {"EquipmentName": {"calendar": {"MonthName": [DayNumbers]}, "events": [{date, purpose, quantity}]}}
    eq_data = {}
    db_eq_names = {e.name for e in Equipment.query.all()}
    
    for req in requests:
        if req.required_date:
            month_name = req.required_date.strftime('%B')
            day = req.required_date.day
            
            is_custom = req.equipment_type not in db_eq_names
            eq_id = "Other" if is_custom else req.equipment_type
            
            if eq_id not in eq_data:
                eq_record = Equipment.query.filter_by(name=eq_id).first()
                if not is_custom and eq_record:
                    eq_qty = eq_record.total_quantity
                    eq_init = eq_record.initial_quantity
                else:
                    eq_qty = 'N/A'
                    eq_init = 'N/A'
                eq_data[eq_id] = {'calendar': {}, 'events': [], 'total_quantity': eq_qty, 'initial_quantity': eq_init}
                
            if month_name not in eq_data[eq_id]['calendar']:
                eq_data[eq_id]['calendar'][month_name] = []
                
            if day not in eq_data[eq_id]['calendar'][month_name]:
                eq_data[eq_id]['calendar'][month_name].append(day)
                
            requester = User.query.get(req.user_id) if hasattr(req, 'user_id') and req.user_id else None
            requester_str = f" - {requester.name} ({requester.role})" if requester else ""
            
            display_title = req.purpose or "General Purpose"
            if is_custom:
                display_title += f" [{req.equipment_type}]"
            
            eq_data[eq_id]['events'].append({
                'month': month_name,
                'date': f"{day} {month_name[:3]}",
                'title': display_title + requester_str,
                'quantity': req.quantity
            })
        
    # Ensure all DB equipments are in eq_data even if they have no requests
    for eq in Equipment.query.all():
        if eq.name not in eq_data:
            eq_data[eq.name] = {'calendar': {}, 'events': [], 'total_quantity': eq.total_quantity, 'initial_quantity': eq.initial_quantity}
            
    equipments = Equipment.query.all()
    return render_template('admin-manage-equipment.html', eq_data=eq_data, equipments=equipments)

@app.route('/admin/misc')
@login_required
def admin_misc():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    return render_template('admin-misc.html')

@app.route('/admin/booking-rules')
@login_required
def admin_booking_rules():
    if current_user.role != 'Admin':
        return redirect(url_for('login'))
    return render_template('admin-booking-rules.html')

@app.route('/api/venue-bookings')
@login_required
def venue_bookings_api():
    # Fetch all approved venue requests
    requests = VenueRequest.query.filter_by(status='Approved').all()
    
    bookings = {}
    for req in requests:
        if req.event_date:
            date_str = req.event_date.strftime('%Y-%m-%d')
            if date_str not in bookings:
                bookings[date_str] = []
            if req.venue not in bookings[date_str]:
                bookings[date_str].append(req.venue)
    
    return {"bookings": bookings}

# Run initialization
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Seed an admin user if not exists
        if not User.query.filter_by(username='admin').first():
            hashed_pw = generate_password_hash('admin123', method='pbkdf2:sha256')
            admin = User(username='admin', password=hashed_pw, role='Admin', name='Super Admin', department='System')
            db.session.add(admin)
            db.session.commit()
            
        # Seed default venues
        if not Venue.query.first():
            default_venues = [
                Venue(name="A Block Seminar Hall", category="Seminar Hall", capacity=150),
                Venue(name="B Block Seminar Hall", category="Seminar Hall", capacity=150),
                Venue(name="C Block Seminar Hall", category="Seminar Hall", capacity=150),
                Venue(name="D Block Seminar Hall", category="Seminar Hall", capacity=150),
                Venue(name="H Block Seminar Halls", category="Seminar Hall", capacity=150),
                Venue(name="G Block Placement Cell G1", category="Seminar Hall", capacity=100),
                Venue(name="G Block Placement Cell G2", category="Seminar Hall", capacity=100),
                Venue(name="Manas Auditorium (D Block)", category="Auditorium", capacity=500),
                Venue(name="Aarambh Auditorium (B Block)", category="Auditorium", capacity=300),
                Venue(name="TEDx Auditorium (E Block)", category="Auditorium", capacity=400),
                Venue(name="APJ Abdul Kalam Auditorium", category="Auditorium", capacity=600),
                Venue(name="A Block Lawn (Open Auditorium)", category="Open Space", capacity=1000),
                Venue(name="A Block Computer Labs", category="Laboratory", capacity=100),
                Venue(name="B Block Pharmacy Labs", category="Laboratory", capacity=100),
                Venue(name="C Block Civil Engineering Labs", category="Laboratory", capacity=100),
                Venue(name="D Block First Year Labs (English Communication, Chemistry, Physics, Computer)", category="Laboratory", capacity=100),
                Venue(name="E Block Electrical & Electronics Labs", category="Laboratory", capacity=100),
                Venue(name="H Block Engineering & Management Labs", category="Laboratory", capacity=100)
            ]
            db.session.bulk_save_objects(default_venues)
            db.session.commit()
            
        # Seed default equipment
        if not Equipment.query.first():
            default_equipments = [
                Equipment(name="Microphones", total_quantity=5, initial_quantity=5),
                Equipment(name="Speakers & Sound Systems", total_quantity=4, initial_quantity=4),
                Equipment(name="Projectors", total_quantity=3, initial_quantity=3),
                Equipment(name="Electronic Lab Equipment", total_quantity=6, initial_quantity=6),
                Equipment(name="Test Tubes", total_quantity=100, initial_quantity=100),
                Equipment(name="Beakers & Flasks", total_quantity=40, initial_quantity=40),
                Equipment(name="Measuring Cylinders", total_quantity=30, initial_quantity=30),
                Equipment(name="General Lab Tools", total_quantity=20, initial_quantity=20)
            ]
            db.session.bulk_save_objects(default_equipments)
            db.session.commit()
            
    app.run(debug=True)
