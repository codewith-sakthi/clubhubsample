#!/usr/bin/env python3
"""
ClubHub MVP - Complete Setup Script
Fixes all issues and starts the application
"""

import os
import sys
import subprocess
import sqlite3
from datetime import datetime

def run_command(command, description):
    """Run a command and return success status"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed")
            return True
        else:
            print(f"❌ {description} failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} failed: {e}")
        return False

def clean_old_database():
    """Remove old database files"""
    print("🧹 Cleaning old database files...")
    db_files = ['clubhub.db', 'clubhub_mvp.db', 'instance/clubhub.db']
    
    for db_file in db_files:
        if os.path.exists(db_file):
            try:
                os.remove(db_file)
                print(f"  ✅ Removed {db_file}")
            except Exception as e:
                print(f"  ⚠️  Could not remove {db_file}: {e}")
    
    # Remove __pycache__ directories
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            try:
                import shutil
                shutil.rmtree(pycache_path)
                print(f"  ✅ Removed {pycache_path}")
            except Exception as e:
                print(f"  ⚠️  Could not remove {pycache_path}: {e}")

def install_dependencies():
    """Install required dependencies"""
    dependencies = [
        "Flask==2.3.3",
        "Flask-SQLAlchemy==3.0.5", 
        "Flask-SocketIO==5.3.6",
        "Flask-JWT-Extended==4.5.3",
        "Flask-CORS==4.0.0",
        "Flask-Migrate==4.0.5",
        "Werkzeug==2.3.7",
        "PyJWT==2.8.0",
        "bcrypt==4.0.1",
        "razorpay==1.4.1",
        "stripe==6.7.0",
        "python-dotenv==1.0.0"
    ]
    
    print("📦 Installing dependencies...")
    for dep in dependencies:
        if not run_command(f"pip install {dep}", f"Installing {dep}"):
            print(f"⚠️  Failed to install {dep}, continuing...")
    
    return True

def create_env_file():
    """Create environment configuration file"""
    env_content = """# ClubHub MVP Configuration
SECRET_KEY=clubhub-mvp-secret-key-change-in-production
FLASK_ENV=development
DATABASE_URL=sqlite:///clubhub_mvp.db

# Payment Gateway Configuration (Test Mode)
RAZORPAY_KEY_ID=your_razorpay_test_key_id
RAZORPAY_KEY_SECRET=your_razorpay_test_key_secret
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key

# JWT Configuration
JWT_SECRET_KEY=jwt-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRES=3600

# Email Configuration (Optional)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created .env configuration file")
    else:
        print("ℹ️  .env file already exists")

def test_imports():
    """Test all required imports"""
    print("🧪 Testing imports...")
    
    try:
        import flask
        print(f"  ✅ Flask {flask.__version__}")
        
        import flask_sqlalchemy
        print("  ✅ Flask-SQLAlchemy")
        
        import flask_socketio
        print("  ✅ Flask-SocketIO")
        
        from models.mvp_models import db, User, Club, Event
        print("  ✅ MVP Models")
        
        from routes.auth import auth_bp
        from routes.clubs import clubs_bp
        from routes.events import events_bp
        from routes.payments import payments_bp
        from routes.analytics import analytics_bp
        from routes.chat import chat_bp
        print("  ✅ Route Blueprints")
        
        from services.chat_service import init_socketio_events
        from services.payment_service_mvp import PaymentService
        print("  ✅ Services")
        
        from app_mvp import create_app
        print("  ✅ App Factory")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Import failed: {e}")
        return False

def setup_database():
    """Setup database with sample data"""
    print("🗄️  Setting up database...")
    
    try:
        from app_mvp import create_app
        from models.mvp_models import db, User, Club, Event, UserRole
        from werkzeug.security import generate_password_hash
        
        app, socketio = create_app()
        
        with app.app_context():
            # Create all tables
            db.create_all()
            print("  ✅ Database tables created")
            
            # Create sample users if they don't exist
            if not User.query.filter_by(username='admin').first():
                admin = User(
                    username='admin',
                    email='admin@clubhub.com',
                    password_hash=generate_password_hash('admin123'),
                    role=UserRole.ADMIN,
                    first_name='Admin',
                    last_name='User',
                    is_active=True
                )
                db.session.add(admin)
                print("  ✅ Created admin user")
            
            if not User.query.filter_by(username='manager').first():
                manager = User(
                    username='manager',
                    email='manager@clubhub.com',
                    password_hash=generate_password_hash('manager123'),
                    role=UserRole.MANAGER,
                    first_name='Manager',
                    last_name='User',
                    is_active=True
                )
                db.session.add(manager)
                print("  ✅ Created manager user")
            
            if not User.query.filter_by(username='member').first():
                member = User(
                    username='member',
                    email='member@clubhub.com',
                    password_hash=generate_password_hash('member123'),
                    role=UserRole.MEMBER,
                    first_name='Member',
                    last_name='User',
                    is_active=True
                )
                db.session.add(member)
                print("  ✅ Created member user")
            
            db.session.commit()
            
            # Show database stats
            user_count = User.query.count()
            club_count = Club.query.count()
            event_count = Event.query.count()
            
            print(f"  📊 Database stats:")
            print(f"     👥 Users: {user_count}")
            print(f"     🏛️  Clubs: {club_count}")
            print(f"     📅 Events: {event_count}")
            
        return True
        
    except Exception as e:
        print(f"  ❌ Database setup failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main setup function"""
    print("🚀 ClubHub MVP - Complete Setup")
    print("=" * 50)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🐍 Python {sys.version}")
    print(f"📁 Directory: {os.getcwd()}")
    print()
    
    steps = [
        ("Clean old files", clean_old_database),
        ("Install dependencies", install_dependencies),
        ("Create configuration", create_env_file),
        ("Test imports", test_imports),
        ("Setup database", setup_database),
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        print(f"🔄 {step_name}...")
        if step_func():
            success_count += 1
            print(f"✅ {step_name} completed")
        else:
            print(f"❌ {step_name} failed")
        print()
    
    print("=" * 50)
    print(f"📊 Setup Results: {success_count}/{len(steps)} steps completed")
    
    if success_count == len(steps):
        print("🎉 ClubHub MVP setup completed successfully!")
        print()
        print("🚀 To start the application:")
        print("   python app_mvp.py")
        print()
        print("🌐 Access URLs:")
        print("   Main site: http://localhost:5000")
        print("   Dashboard: http://localhost:5000/dashboard")
        print()
        print("🔐 Demo accounts:")
        print("   Admin:   admin / admin123")
        print("   Manager: manager / manager123")
        print("   Member:  member / member123")
        print()
        print("💡 Features available:")
        print("   ✅ User authentication & roles")
        print("   ✅ Club management")
        print("   ✅ Event management with RSVP")
        print("   ✅ Payment processing (test mode)")
        print("   ✅ Real-time chat")
        print("   ✅ Analytics dashboard")
        print()
        
        # Ask if user wants to start the server
        try:
            start_server = input("🤔 Start the server now? (y/n): ").lower().strip()
            if start_server in ['y', 'yes']:
                print("🚀 Starting ClubHub MVP server...")
                from app_mvp import create_app
                app, socketio = create_app()
                print("✅ Server starting on http://localhost:5000")
                print("💡 Press Ctrl+C to stop the server")
                socketio.run(app, debug=True, host='0.0.0.0', port=5000)
        except KeyboardInterrupt:
            print("\n👋 Setup completed. Run 'python app_mvp.py' to start the server.")
        except Exception as e:
            print(f"⚠️  Could not start server automatically: {e}")
            print("💡 Run 'python app_mvp.py' manually to start the server.")
    else:
        print("⚠️  Setup incomplete. Please fix the issues above.")
        print()
        print("💡 Common solutions:")
        print("   1. Ensure Python 3.8+ is installed")
        print("   2. Activate virtual environment")
        print("   3. Check internet connection for package installation")
        print("   4. Verify file permissions")

if __name__ == "__main__":
    main()
