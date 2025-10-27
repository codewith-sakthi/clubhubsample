#!/usr/bin/env python3
"""
ClubHub MVP - Diagnostic Script
Identifies and fixes common issues
"""

import sys
import os
import traceback
from datetime import datetime

def test_step(step_name, test_func):
    """Run a test step and report results"""
    print(f"🔍 {step_name}...", end=" ", flush=True)
    try:
        result = test_func()
        if result:
            print("✅")
            return True
        else:
            print("❌")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_python_version():
    """Test Python version"""
    return sys.version_info >= (3, 8)

def test_basic_imports():
    """Test basic Flask imports"""
    import flask
    import flask_sqlalchemy
    import flask_socketio
    import werkzeug
    return True

def test_model_imports():
    """Test model imports"""
    from models.mvp_models import db, User, Club, Event, UserRole
    return True

def test_route_imports():
    """Test route imports"""
    from routes.auth import auth_bp
    from routes.clubs import clubs_bp
    from routes.events import events_bp
    from routes.payments import payments_bp
    from routes.analytics import analytics_bp
    from routes.chat import chat_bp
    return True

def test_service_imports():
    """Test service imports"""
    from services.chat_service import init_socketio_events
    from services.payment_service_mvp import PaymentService
    return True

def test_app_creation():
    """Test app creation"""
    from app_mvp import create_app
    app, socketio = create_app()
    return app is not None and socketio is not None

def test_database_setup():
    """Test database setup"""
    from app_mvp import create_app
    from models.mvp_models import db, User
    
    app, socketio = create_app()
    with app.app_context():
        db.create_all()
        return True

def main():
    """Run diagnostic tests"""
    print("🏥 ClubHub MVP - Diagnostic Tool")
    print("=" * 50)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🐍 Python {sys.version}")
    print(f"📁 Directory: {os.getcwd()}")
    print()
    
    tests = [
        ("Python Version (3.8+)", test_python_version),
        ("Basic Flask Imports", test_basic_imports),
        ("Model Imports", test_model_imports),
        ("Route Imports", test_route_imports),
        ("Service Imports", test_service_imports),
        ("App Creation", test_app_creation),
        ("Database Setup", test_database_setup),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        if test_step(test_name, test_func):
            passed += 1
        else:
            failed += 1
    
    print()
    print("=" * 50)
    print(f"📊 Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All tests passed! ClubHub MVP is ready to run.")
        print()
        print("🚀 To start the application:")
        print("   python app_mvp.py")
        print()
        print("🌐 Then visit: http://localhost:5000")
        print("🔐 Demo accounts:")
        print("   admin / admin123")
        print("   manager / manager123")
        print("   member / member123")
        
        # Try to start the app
        print()
        print("🔄 Attempting to start the server...")
        try:
            from app_mvp import create_app
            app, socketio = create_app()
            
            print("✅ App created successfully")
            print("🌐 Starting server on http://localhost:5000")
            print("💡 Press Ctrl+C to stop")
            print("=" * 50)
            
            socketio.run(app, debug=True, host='0.0.0.0', port=5000)
            
        except KeyboardInterrupt:
            print("\n👋 Server stopped by user")
        except Exception as e:
            print(f"❌ Server start failed: {e}")
            traceback.print_exc()
    else:
        print("⚠️  Some tests failed. Please fix the issues:")
        print()
        print("💡 Common solutions:")
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Check Python version: python --version")
        print("   3. Verify file structure and imports")
        print("   4. Check for syntax errors in Python files")

if __name__ == "__main__":
    main()
