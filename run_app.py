#!/usr/bin/env python3
"""
Simple runner for ClubHub application
"""

import sys
import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

# Create Flask app
app = Flask(__name__)
app.secret_key = 'clubhub-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///clubhub.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# Simple User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='student')  # student, staff
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

# Simple Club model
class Club(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def root():
    if 'user_id' not in session:
        return render_template('landing.html')
    return redirect(url_for('home'))

@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('role', 'student')
    if user_role == 'staff':
        return redirect(url_for('staff_dashboard'))
    else:
        return redirect(url_for('student_dashboard'))

@app.route('/student-dashboard')
def student_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Sample data
    clubs = [
        {'id': 1, 'name': 'Tech Club', 'desc': 'Technology and coding', 'members': 45},
        {'id': 2, 'name': 'Music Club', 'desc': 'Music and performing arts', 'members': 32},
        {'id': 3, 'name': 'Sports Club', 'desc': 'Fitness and sports', 'members': 67}
    ]
    
    stats = {
        'total_clubs': len(clubs),
        'total_members': sum(club['members'] for club in clubs),
        'active_events': 5,
        'upcoming_tasks': 3
    }
    
    return render_template('student_dashboard.html', clubs=clubs, stats=stats, user_role='student')

@app.route('/staff-dashboard')
def staff_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Sample data
    clubs = [
        {'id': 1, 'name': 'Tech Club', 'desc': 'Technology and coding', 'members': 45},
        {'id': 2, 'name': 'Music Club', 'desc': 'Music and performing arts', 'members': 32},
        {'id': 3, 'name': 'Sports Club', 'desc': 'Fitness and sports', 'members': 67}
    ]
    
    stats = {
        'total_clubs': len(clubs),
        'total_members': sum(club['members'] for club in clubs),
        'active_events': 5,
        'upcoming_tasks': 3,
        'budget': 15000,
        'pending_approvals': 2
    }
    
    return render_template('staff_dashboard.html', clubs=clubs, stats=stats, user_role='staff')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            
            flash(f'Welcome back, {user.username}!')
            
            if user.role == 'staff':
                return redirect(url_for('staff_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid credentials.')
    
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role', 'student')
        first_name = request.form.get('first_name', '')
        last_name = request.form.get('last_name', '')
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists.')
            return render_template('auth/register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists.')
            return render_template('auth/register.html')
        
        # Create new user
        user = User(
            username=username,
            email=email,
            role=role,
            first_name=first_name,
            last_name=last_name
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash(f'Registration successful as {role}! Please log in.')
        return redirect(url_for('login'))
    
    return render_template('auth/register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('login'))

@app.route('/events')
def events():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('role', 'student')
    
    # Sample events data
    events_data = [
        {
            'id': 1,
            'title': 'Tech Workshop: AI in Web Development',
            'date': 'Jan 20, 2024',
            'time': '2:00 PM',
            'location': 'Computer Lab A',
            'attendees': 25
        },
        {
            'id': 2,
            'title': 'Winter Melodies Concert',
            'date': 'Jan 25, 2024',
            'time': '6:00 PM',
            'location': 'Main Auditorium',
            'attendees': 120
        }
    ]
    
    return render_template('events.html', events=events_data, user_role=user_role)

@app.route('/tasks')
def tasks():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('role', 'student')
    
    # Sample participants
    participants = [
        {'username': 'john_doe', 'email': 'john@college.edu'},
        {'username': 'jane_smith', 'email': 'jane@college.edu'},
        {'username': 'mike_wilson', 'email': 'mike@college.edu'}
    ]
    
    return render_template('tasks.html', participants=participants, user_role=user_role)

@app.route('/announcements')
def announcements():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('role', 'student')
    
    # Sample participants
    participants = [
        {'username': 'john_doe', 'email': 'john@college.edu'},
        {'username': 'jane_smith', 'email': 'jane@college.edu'},
        {'username': 'mike_wilson', 'email': 'mike@college.edu'}
    ]
    
    return render_template('announcements.html', participants=participants, user_role=user_role)

@app.route('/members')
def members():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('role', 'student')
    
    # Sample participants
    participants = [
        {'username': 'john_doe', 'email': 'john@college.edu'},
        {'username': 'jane_smith', 'email': 'jane@college.edu'},
        {'username': 'mike_wilson', 'email': 'mike@college.edu'}
    ]
    
    return render_template('members.html', participants=participants, user_role=user_role)

@app.route('/create-event', methods=['GET', 'POST'])
def create_event():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'staff':
        flash('Access denied. Staff privileges required.')
        return redirect(url_for('events'))
    
    if request.method == 'POST':
        flash('Event created successfully! (Demo mode)')
        return redirect(url_for('events'))
    
    return render_template('create_event.html')

def create_sample_data():
    """Create sample users for testing"""
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@clubhub.com',
            role='staff',
            first_name='Admin',
            last_name='User'
        )
        admin.set_password('admin123')
        db.session.add(admin)
    
    if not User.query.filter_by(username='student1').first():
        student = User(
            username='student1',
            email='student1@college.edu',
            role='student',
            first_name='John',
            last_name='Doe'
        )
        student.set_password('student123')
        db.session.add(student)
    
    db.session.commit()
    print("Sample users created:")
    print("- admin / admin123 (staff)")
    print("- student1 / student123 (student)")

if __name__ == '__main__':
    print("Starting ClubHub application...")
    
    with app.app_context():
        db.create_all()
        create_sample_data()
    
    print("Server starting on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
