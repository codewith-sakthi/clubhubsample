"""
ClubHub MVP - Phase 1 Launch-Ready Product
Complete Flask-based Club Management System with all MVP features
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Configuration
    app.config.update({
        'SECRET_KEY': os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production'),
        'SQLALCHEMY_DATABASE_URI': os.environ.get('DATABASE_URL', 'postgresql://localhost/clubhub_mvp'),
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'JWT_SECRET_KEY': os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key'),
        'JWT_ACCESS_TOKEN_EXPIRES': timedelta(hours=24),
        
        # Payment Configuration
        'RAZORPAY_KEY_ID': os.environ.get('RAZORPAY_KEY_ID'),
        'RAZORPAY_KEY_SECRET': os.environ.get('RAZORPAY_KEY_SECRET'),
        'STRIPE_SECRET_KEY': os.environ.get('STRIPE_SECRET_KEY'),
        'STRIPE_PUBLISHABLE_KEY': os.environ.get('STRIPE_PUBLISHABLE_KEY'),
    })
    
    # Initialize database first
    from models.mvp_models import db
    db.init_app(app)
    migrate = Migrate(app, db)
    jwt = JWTManager(app)
    cors = CORS(app)
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

    # Import and register blueprints
    from routes.auth import auth_bp
    from routes.clubs import clubs_bp
    from routes.events import events_bp
    from routes.payments import payments_bp
    from routes.analytics import analytics_bp
    from routes.chat import chat_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(clubs_bp, url_prefix='/clubs')
    app.register_blueprint(events_bp, url_prefix='/events')
    app.register_blueprint(payments_bp, url_prefix='/payments')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    app.register_blueprint(chat_bp, url_prefix='/chat')

    # Initialize SocketIO events
    from services.chat_service import init_socketio_events
    init_socketio_events(socketio)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    # Main routes
    @app.route('/')
    def index():
        """Landing page"""
        if 'user_id' in session:
            return redirect(url_for('dashboard'))

        # Get some stats for homepage
        from models.mvp_models import Club, Event, User
        stats = {
            'total_clubs': Club.query.filter_by(is_active=True).count(),
            'total_events': Event.query.count(),
            'total_users': User.query.filter_by(is_active=True).count()
        }

        return render_template('index.html', stats=stats)

    @app.route('/dashboard')
    def dashboard():
        """User dashboard"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))

        from models.mvp_models import User, Event
        user = User.query.get(session['user_id'])
        if not user:
            session.clear()
            return redirect(url_for('auth.login'))

        # Get user's clubs and recent events
        user_clubs = user.clubs_joined.filter_by(is_active=True).limit(5).all()

        # Get upcoming events from user's clubs
        upcoming_events = []
        for club in user_clubs:
            club_events = club.events.filter(
                Event.start_datetime > datetime.utcnow()
            ).order_by(Event.start_datetime).limit(3).all()
            upcoming_events.extend(club_events)

        # Sort by date and limit
        upcoming_events.sort(key=lambda x: x.start_datetime)
        upcoming_events = upcoming_events[:5]

        dashboard_data = {
            'user': user,
            'clubs': user_clubs,
            'upcoming_events': upcoming_events,
            'stats': {
                'clubs_joined': len(user_clubs),
                'events_attending': len(upcoming_events)
            }
        }

        return render_template('dashboard.html', **dashboard_data)

    @app.route('/api/health')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0'
        })

    # Initialize database with sample data
    with app.app_context():
        from models.mvp_models import User, UserRole, Club
        db.create_all()

        # Create admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@clubhub.com',
                password_hash=generate_password_hash('admin123'),
                full_name='System Administrator',
                role=UserRole.ADMIN,
                is_active=True
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created: admin / admin123")

        # Create sample manager user
        manager = User.query.filter_by(username='manager').first()
        if not manager:
            manager = User(
                username='manager',
                email='manager@clubhub.com',
                password_hash=generate_password_hash('manager123'),
                full_name='Club Manager',
                role=UserRole.MANAGER,
                is_active=True
            )
            db.session.add(manager)
            db.session.commit()
            print("✅ Manager user created: manager / manager123")

        # Create sample member user
        member = User.query.filter_by(username='member').first()
        if not member:
            member = User(
                username='member',
                email='member@clubhub.com',
                password_hash=generate_password_hash('member123'),
                full_name='Club Member',
                role=UserRole.MEMBER,
                is_active=True
            )
            db.session.add(member)
            db.session.commit()
            print("✅ Member user created: member / member123")

    return app, socketio

if __name__ == '__main__':
    app, socketio = create_app()

    # Run the application
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') != 'production'

    print("🚀 ClubHub MVP starting...")
    print("📊 Dashboard: http://localhost:5000/dashboard")
    print("🔐 Admin Login: admin / admin123")
    print("👥 Manager Login: manager / manager123")
    print("👤 Member Login: member / member123")

    socketio.run(app, debug=debug, host='0.0.0.0', port=port)
