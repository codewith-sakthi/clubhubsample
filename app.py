# View club members and their details

from flask_sqlalchemy import SQLAlchemy
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import json
from datetime import datetime, timedelta
try:
    from flask_socketio import SocketIO, emit, join_room, leave_room
    SOCKETIO_AVAILABLE = True
except ImportError:
    SOCKETIO_AVAILABLE = False
    print("Flask-SocketIO not installed. Real-time features will be limited.")



app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Needed for session management
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///clubhub.db'

# Initialize SQLAlchemy
from models import db
db.init_app(app)

# Initialize SocketIO if available
if SOCKETIO_AVAILABLE:
    socketio = SocketIO(app, cors_allowed_origins="*")
else:
    socketio = None

# Import models after db is initialized
from models.user import User
from models.club import Club
from models.event import Event, RSVP
from models.task import Task, TaskComment
from models.announcement import Announcement
from models.notification import Notification

# Import routes (if they exist)
try:
    from routes.event import event_bp
    app.register_blueprint(event_bp)
except ImportError:
    pass

try:
    from routes.forum import forum_bp
    app.register_blueprint(forum_bp)
except ImportError:
    pass

# API Helper Functions  
def api_response(success=True, data=None, message=None, status_code=200):
    """Standard API response format"""
    response = {
        'success': success,
        'timestamp': datetime.now().isoformat()
    }

    if data is not None:
        response['data'] = data

    if message:
        response['message'] = message

    return jsonify(response), status_code

def api_error(message, status_code=400, error_code=None):
    """Standard API error response"""
    response = {
        'success': False,
        'message': message,
        'timestamp': datetime.now().isoformat()
    }

    if error_code:
        response['error_code'] = error_code

    return jsonify(response), status_code

def is_api_request():
    """Check if request expects JSON response"""
    return (request.headers.get('Accept') == 'application/json' or
            request.headers.get('Content-Type') == 'application/json' or
            request.args.get('format') == 'json')

# Role-based access control helpers
def require_login():
    """Decorator to require login"""
    def decorator(f):
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

def require_staff():
    """Decorator to require staff role"""
    def decorator(f):
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if session.get('role') != 'staff':
                flash('Access denied. Staff privileges required.')
                return redirect(url_for('home'))
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

def is_staff():
    """Check if current user is staff"""
    return session.get('role') == 'staff'

def is_student():
    """Check if current user is student"""
    return session.get('role') == 'student'

def get_current_user():
    """Get current user object"""
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None
@app.route('/club/<int:club_id>/members')
def club_members(club_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # Find the club by id (assuming Club model is imported and has members relationship)
    from models.club import Club
    club = Club.query.get_or_404(club_id)
    members = club.members  # List of User objects
    return render_template('club_members.html', members=members, club=club)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    error = None
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        # Check if email is taken by another user
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != user.id:
            error = 'Email already in use.'
        else:
            user.username = username
            user.email = email
            if password:
                user.password = generate_password_hash(password)
            db.session.commit()
            flash('Profile updated successfully!')
            return redirect(url_for('profile'))
    return render_template('profile.html', user=user, error=error)


@app.route('/')
def root():
    if 'user_id' not in session:
        return render_template('landing.html')
    return redirect(url_for('home'))



@app.route('/events')
def events():
    if 'user_id' not in session:
        if is_api_request():
            return api_error('Authentication required', 401)
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    user_role = session.get('role', 'student')

    if not hasattr(user, 'clubs') or not user.clubs:
        message = 'Register in a club to see events.'
        if is_api_request():
            return api_response(data={'events': [], 'message': message})
        return render_template('events.html', message=message, user_role=user_role)

    club = user.clubs[0]
    participants = club.members

    # Mock events data (in real app, query from database)
    events_data = [
        {
            'id': 1,
            'title': 'Tech Talk: AI in Web Development',
            'date': '2024-01-15',
            'time': '14:00',
            'location': 'Auditorium A',
            'description': 'Learn about the latest AI tools for web development',
            'attendees': 45
        },
        {
            'id': 2,
            'title': 'Music Concert: Winter Melodies',
            'date': '2024-01-20',
            'time': '18:00',
            'location': 'Main Hall',
            'description': 'An evening of beautiful winter-themed music',
            'attendees': 120
        }
    ]

    if is_api_request():
        return api_response(data={'events': events_data, 'club': {'name': club.name if hasattr(club, 'name') else 'Club'}})

    return render_template('events.html', club=club, participants=participants, events=events_data, user_role=user_role)

@app.route('/create-club', methods=['GET', 'POST'])
def create_club():
    if 'user_id' not in session or session.get('role') != 'staff':
        flash('You must be logged in as staff to create a club.')
        return redirect(url_for('login'))

    from models.club import Club
    from models import db
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        category = request.form.get('category')
        staff_id = session['user_id']
        # Handle logo upload (optional)
        logo_file = request.files.get('logo')
        logo_filename = None
        if logo_file and logo_file.filename:
            import os
            from werkzeug.utils import secure_filename
            uploads_dir = os.path.join('static', 'uploads', 'club_logos')
            os.makedirs(uploads_dir, exist_ok=True)
            logo_filename = secure_filename(logo_file.filename)
            logo_path = os.path.join(uploads_dir, logo_filename)
            logo_file.save(logo_path)

        # Check for duplicate club name
        if Club.query.filter_by(name=name).first():
            flash('A club with this name already exists.')
            return redirect(url_for('create_club'))

        new_club = Club(name=name, description=description, staff_id=staff_id)
        if hasattr(new_club, 'category'):
            new_club.category = category
        if logo_filename and hasattr(new_club, 'logo'):
            new_club.logo = logo_filename

        db.session.add(new_club)
        db.session.commit()

        flash(f'Club "{name}" created successfully!')
        return redirect(url_for('staff_dashboard'))

    # GET: Show the create club form
    return render_template('create_club.html')

@app.route('/create-event', methods=['GET', 'POST'])
def create_event():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'staff':
        flash('Access denied. Staff privileges required.')
        return redirect(url_for('events'))

    if request.method == 'POST':
        try:
            # Get form data
            title = request.form.get('title')
            description = request.form.get('description')
            date_str = request.form.get('date')
            location = request.form.get('location')
            max_attendees = request.form.get('max_attendees')
            event_type = request.form.get('event_type', 'general')

            # Parse date
            event_date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')

            # Get user's managed club (for simplicity, use first one)
            user = User.query.get(session['user_id'])
            club = user.managed_clubs[0] if user.managed_clubs else None

            if not club:
                flash('You must be managing a club to create events.')
                return redirect(url_for('events'))

            # Create event
            event = Event(
                title=title,
                description=description,
                date=event_date,
                location=location,
                max_attendees=int(max_attendees) if max_attendees else None,
                event_type=event_type,
                created_by=session['user_id'],
                club_id=club.id
            )

            db.session.add(event)
            db.session.commit()

            flash(f'Event "{title}" created successfully!')
            return redirect(url_for('events'))

        except Exception as e:
            flash(f'Error creating event: {str(e)}')
            return redirect(url_for('create_event'))

    return render_template('create_event.html')

@app.route('/events/<int:event_id>')
def event_detail_page(event_id):
    return render_template('event_detail.html')

@app.route('/tasks')
def tasks():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    user_role = session.get('role', 'student')

    if not hasattr(user, 'clubs') or not user.clubs:
        message = 'Register in a club to see tasks.'
        return render_template('tasks.html', message=message, user_role=user_role)
    club = user.clubs[0]
    participants = club.members
    return render_template('tasks.html', club=club, participants=participants, user_role=user_role)

@app.route('/announcements')
def announcements():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    user_role = session.get('role', 'student')

    # Assume user.clubs is a list of clubs the user is a member of
    if not hasattr(user, 'clubs') or not user.clubs:
        message = 'Register in a club to see announcements.'
        return render_template('announcements.html', message=message, user_role=user_role)
    # Show participants for the first club (or all clubs if you want)
    club = user.clubs[0]
    participants = club.members  # Assuming club.members is a list of User objects
    return render_template('announcements.html', club=club, participants=participants, user_role=user_role)

@app.route('/members')
def members():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    user_role = session.get('role', 'student')

    if not hasattr(user, 'clubs') or not user.clubs:
        message = 'Register in a club to see members.'
        return render_template('members.html', message=message, user_role=user_role)
    club = user.clubs[0]
    participants = club.members
    return render_template('members.html', club=club, participants=participants, user_role=user_role)

@app.route('/home')
def home():
    # Redirect to appropriate dashboard based on role
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if session.get('role') == 'staff':
        return redirect(url_for('staff_dashboard'))
    else:
        return redirect(url_for('student_dashboard'))

@app.route('/student-dashboard')
def student_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if session.get('role') != 'student':
        return redirect(url_for('staff_dashboard'))

    # Only show clubs created by staff (i.e., clubs with a staff_id set)
    from models.club import Club
    clubs = Club.query.filter(Club.staff_id.isnot(None)).all()
    clubs_data = [
        {
            'id': club.id,
            'name': club.name,
            'desc': club.description,
            'url': f'/clubs/{club.id}',
            'members': len(club.members)
        }
        for club in clubs
    ]
    # Check if student is a member of any club
    user = User.query.get(session['user_id'])
    joined_clubs = user.clubs_joined if hasattr(user, 'clubs_joined') else []
    stats = {
        'total_clubs': len(clubs_data)
    }
    if joined_clubs:
        stats['upcoming_events'] = 12
        stats['active_tasks'] = 30

    # Return JSON for API requests
    if is_api_request():
        return api_response(data={'clubs': clubs_data, 'stats': stats})

    # Return template for regular requests
    return render_template('student_dashboard.html', clubs=clubs_data, stats=stats, user_role='student')

@app.route('/staff-dashboard')
def staff_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if session.get('role') != 'staff':
        return redirect(url_for('student_dashboard'))

    from models.club import Club
    staff_id = session['user_id']
    clubs = Club.query.filter_by(staff_id=staff_id).all()
    clubs_data = [
        {
            'id': club.id,
            'name': club.name,
            'desc': club.description,
            'url': f'/clubs/{club.id}',
            'members': len(club.members),
            'budget': getattr(club, 'budget', 0),
            'events': 0  # Placeholder, update if you have events
        }
        for club in clubs
    ]
    stats = {
        'total_clubs': len(clubs_data),
        'upcoming_events': 12,
        'active_tasks': 30,
        'total_members': sum(club['members'] for club in clubs_data),
        'total_budget': sum(club['budget'] for club in clubs_data),
        'pending_approvals': 5
    }

    # Return JSON for API requests
    if is_api_request():
        return api_response(data={'clubs': clubs_data, 'stats': stats})

    # Return template for regular requests
    return render_template('staff_dashboard.html', clubs=clubs_data, stats=stats, user_role='staff')

@app.route('/api/stats')
def api_stats():
    """API endpoint for real-time stats updates"""
    if 'user_id' not in session:
        return api_error('Authentication required', 401)

    # Get real-time stats (in a real app, this would query the database)
    stats = {
        'total_clubs': 0,
        'upcoming_events': 12,
        'active_tasks': 30,
        'total_members': 191,
        'last_updated': datetime.now().isoformat()
    }

    return api_response(data=stats)

# WebSocket Events (if SocketIO is available)
if SOCKETIO_AVAILABLE:
    @socketio.on('connect')
    def handle_connect():
        print(f'Client connected: {request.sid}')
        emit('connected', {'message': 'Connected to ClubHub real-time updates'})

    @socketio.on('disconnect')
    def handle_disconnect():
        print(f'Client disconnected: {request.sid}')

    @socketio.on('join_club_room')
    def handle_join_club_room(data):
        club_id = data.get('club_id')
        if club_id:
            join_room(f'club_{club_id}')
            emit('joined_room', {'club_id': club_id, 'message': f'Joined club {club_id} updates'})

    @socketio.on('leave_club_room')
    def handle_leave_club_room(data):
        club_id = data.get('club_id')
        if club_id:
            leave_room(f'club_{club_id}')
            emit('left_room', {'club_id': club_id, 'message': f'Left club {club_id} updates'})

    @socketio.on('request_stats_update')
    def handle_stats_update():
        # Simulate real-time stats
        import random
        stats = {
            'total_clubs': 5,
            'upcoming_events': random.randint(10, 15),
            'active_tasks': random.randint(25, 35),
            'total_members': random.randint(180, 200),
            'last_updated': datetime.now().isoformat()
        }
        emit('stats_updated', stats, broadcast=True)

    def broadcast_club_update(club_id, update_type, data):
        """Broadcast updates to all clients in a club room"""
        if socketio:
            socketio.emit('club_update', {
                'club_id': club_id,
                'type': update_type,
                'data': data,
                'timestamp': datetime.now().isoformat()
            }, room=f'club_{club_id}')

    def broadcast_global_notification(message, notification_type='info'):
        """Broadcast notifications to all connected clients"""
        if socketio:
            socketio.emit('global_notification', {
                'message': message,
                'type': notification_type,
                'timestamp': datetime.now().isoformat()
            }, broadcast=True)

@app.route('/api/join_club', methods=['POST'])
def api_join_club():
    """API endpoint for joining a club"""
    if 'user_id' not in session:
        return api_error('Authentication required', 401)

    data = request.get_json()
    club_id = data.get('club_id')
    club_name = data.get('club_name', 'Unknown Club')

    # Simulate joining process
    # In a real app, this would update the database

    # Broadcast the update if SocketIO is available
    if SOCKETIO_AVAILABLE and socketio:
        broadcast_club_update(club_id, 'member_joined', {
            'user_id': session['user_id'],
            'club_name': club_name
        })
        broadcast_global_notification(f'New member joined {club_name}!', 'success')

    return api_response(data={'message': f'Successfully joined {club_name}'})

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username_or_email = request.form['username']
        password = request.form['password']
        # Try to find user by username or email
        user = User.query.filter((User.username == username_or_email) | (User.email == username_or_email)).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['role'] = user.role
            session['username'] = user.username

            # Check if profile is complete (username and email must not be empty)
            if not user.username or not user.email:
                flash('Please complete your profile.')
                return redirect(url_for('profile'))

            # Role-based redirect with welcome message
            if user.role == 'staff':
                flash(f'Welcome back, {user.username}! You have staff privileges.')
                return redirect(url_for('staff_dashboard'))
            else:
                flash(f'Welcome back, {user.username}!')
                return redirect(url_for('student_dashboard'))
        else:
            error = 'Invalid credentials.'
    return render_template('auth/login.html', error=error)

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        # Validate role
        if role not in ['student', 'staff']:
            error = 'Invalid role selected.'
        elif User.query.filter_by(email=email).first():
            error = 'Email already registered.'
        elif User.query.filter_by(username=username).first():
            error = 'Username already taken.'
        else:
            hashed_pw = generate_password_hash(password)
            user = User(username=username, email=email, password=hashed_pw, role=role)
            db.session.add(user)
            db.session.commit()
            flash(f'Registration successful as {role}! Please log in.')
            return redirect(url_for('login'))
    return render_template('auth/register.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))



def create_sample_data():
    """Create sample data for demonstration"""
    # Create sample users
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@clubhub.com',
            role='staff',
            first_name='Admin',
            last_name='User'
        )
        admin.password = 'admin123'
        db.session.add(admin)

    if not User.query.filter_by(username='student1').first():
        student = User(
            username='student1',
            email='student1@college.edu',
            role='student',
            first_name='John',
            last_name='Doe'
        )
        student.password = 'student123'
        db.session.add(student)

    if not User.query.filter_by(username='student2').first():
        student2 = User(
            username='student2',
            email='student2@college.edu',
            role='student',
            first_name='Jane',
            last_name='Smith'
        )
        student2.password = 'student123'
        db.session.add(student2)

    # Create sample clubs
    if not Club.query.filter_by(name='Tech Club').first():
        tech_club = Club(
            name='Tech Club',
            description='Focuses on technology, coding, and innovation.',
            category='tech',
            staff_id=1,  # Admin user
            max_members=50
        )
        db.session.add(tech_club)

    if not Club.query.filter_by(name='Music Club').first():
        music_club = Club(
            name='Music Club',
            description='For students interested in music and performing arts.',
            category='music',
            staff_id=1,
            max_members=30
        )
        db.session.add(music_club)

    if not Club.query.filter_by(name='Sports Club').first():
        sports_club = Club(
            name='Sports Club',
            description='Promoting fitness and sports activities.',
            category='sports',
            staff_id=1,
            max_members=75
        )
        db.session.add(sports_club)

    db.session.commit()

    # Add students to clubs
    tech_club = Club.query.filter_by(name='Tech Club').first()
    music_club = Club.query.filter_by(name='Music Club').first()
    student1 = User.query.filter_by(username='student1').first()
    student2 = User.query.filter_by(username='student2').first()

    if tech_club and student1 and student1 not in tech_club.members:
        tech_club.members.append(student1)
    if music_club and student2 and student2 not in music_club.members:
        music_club.members.append(student2)

    # Create sample events
    if not Event.query.filter_by(title='Tech Workshop: AI in Web Development').first():
        event1 = Event(
            title='Tech Workshop: AI in Web Development',
            description='Learn how to integrate AI into your web applications.',
            date=datetime.utcnow() + timedelta(days=7),
            location='Computer Lab A',
            max_attendees=25,
            event_type='workshop',
            created_by=1,
            club_id=tech_club.id if tech_club else 1
        )
        db.session.add(event1)

    if not Event.query.filter_by(title='Winter Melodies Concert').first():
        event2 = Event(
            title='Winter Melodies Concert',
            description='A beautiful evening of music and performances.',
            date=datetime.utcnow() + timedelta(days=14),
            location='Main Auditorium',
            max_attendees=200,
            event_type='social',
            created_by=1,
            club_id=music_club.id if music_club else 1
        )
        db.session.add(event2)

    # Create sample tasks
    if not Task.query.filter_by(title='Organize Tech Workshop').first():
        task1 = Task(
            title='Organize Tech Workshop',
            description='Plan and organize the upcoming tech workshop on AI in web development.',
            priority='high',
            status='in_progress',
            progress=75,
            due_date=datetime.utcnow() + timedelta(days=5),
            created_by=1,
            assigned_to=2,
            club_id=tech_club.id if tech_club else 1
        )
        db.session.add(task1)

    if not Task.query.filter_by(title='Prepare Music Concert').first():
        task2 = Task(
            title='Prepare Music Concert',
            description='Organize the winter melodies concert including song selection and rehearsals.',
            priority='medium',
            status='todo',
            progress=25,
            due_date=datetime.utcnow() + timedelta(days=10),
            created_by=1,
            assigned_to=3,
            club_id=music_club.id if music_club else 1
        )
        db.session.add(task2)

    # Create sample announcements
    if not Announcement.query.filter_by(title='Welcome to ClubHub!').first():
        announcement1 = Announcement(
            title='Welcome to ClubHub!',
            content='Welcome to our new club management system. Explore all the features and stay connected!',
            priority='high',
            is_pinned=True,
            created_by=1,
            club_id=tech_club.id if tech_club else 1
        )
        db.session.add(announcement1)

    if not Announcement.query.filter_by(title='Upcoming Events').first():
        announcement2 = Announcement(
            title='Upcoming Events',
            content='Check out our exciting upcoming events and make sure to register early!',
            priority='normal',
            created_by=1,
            club_id=music_club.id if music_club else 1
        )
        db.session.add(announcement2)

    db.session.commit()
    print("Sample data created successfully!")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_sample_data()

    if SOCKETIO_AVAILABLE and socketio:
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)

@app.route('/forum')
def forum_page():
    return render_template('forum.html')

@app.route('/forum/<int:topic_id>')
def forum_topic_page(topic_id):
    return render_template('forum_topic.html')
