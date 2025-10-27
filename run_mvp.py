#!/usr/bin/env python3
"""
ClubHub MVP - Simple runner script
"""

import sys
import os
from datetime import datetime

def main():
    print("=" * 60)
    print("🚀 ClubHub MVP - Club Management System")
    print("=" * 60)
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🐍 Python version: {sys.version}")
    print(f"📁 Working directory: {os.getcwd()}")
    print()
    
    try:
        print("📦 Testing imports...")
        
        # Test Flask imports
        import flask
        print(f"  ✅ Flask {flask.__version__}")
        
        import flask_sqlalchemy
        print(f"  ✅ Flask-SQLAlchemy")
        
        import flask_socketio
        print(f"  ✅ Flask-SocketIO")
        
        import werkzeug
        print(f"  ✅ Werkzeug {werkzeug.__version__}")
        
        # Test model imports
        from models.mvp_models import db, User, Club, Event, UserRole
        print(f"  ✅ MVP Models")
        
        # Test route imports
        from routes.auth import auth_bp
        from routes.clubs import clubs_bp
        from routes.events import events_bp
        from routes.payments import payments_bp
        from routes.analytics import analytics_bp
        from routes.chat import chat_bp
        print(f"  ✅ Route Blueprints")
        
        # Test services
        from services.chat_service import init_socketio_events
        from services.payment_service_mvp import PaymentService
        print(f"  ✅ Services")
        
        print()
        print("🏗️  Creating application...")
        
        # Create app
        from app_mvp import create_app
        app, socketio = create_app()
        print(f"  ✅ Flask app created")
        
        # Test database
        with app.app_context():
            print("🗄️  Setting up database...")
            db.create_all()
            print(f"  ✅ Database tables created")
            
            # Check for existing users
            admin_user = User.query.filter_by(username='admin').first()
            if admin_user:
                print(f"  ✅ Admin user exists: {admin_user.username}")
            else:
                print(f"  ℹ️  Admin user will be created on first run")
            
            user_count = User.query.count()
            club_count = Club.query.count()
            event_count = Event.query.count()
            
            print(f"  📊 Database stats:")
            print(f"     👥 Users: {user_count}")
            print(f"     🏛️  Clubs: {club_count}")
            print(f"     📅 Events: {event_count}")
        
        print()
        print("🎉 All systems ready!")
        print()
        print("🌐 Starting web server...")
        print("   📍 URL: http://localhost:5000")
        print("   🔐 Demo accounts:")
        print("      Admin:   admin / admin123")
        print("      Manager: manager / manager123")
        print("      Member:  member / member123")
        print()
        print("💡 Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Start the server
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print()
        print("💡 Solution: Install missing dependencies")
        print("   pip install -r requirements.txt")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
