#!/usr/bin/env python3
"""
Test script to verify ClubHub MVP setup
"""

import sys
import os

def test_python_version():
    """Test Python version"""
    print(f"Python version: {sys.version}")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    print("✅ Python version OK")
    return True

def test_imports():
    """Test required imports"""
    try:
        import flask
        print(f"✅ Flask {flask.__version__} imported")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import flask_sqlalchemy
        print(f"✅ Flask-SQLAlchemy imported")
    except ImportError as e:
        print(f"❌ Flask-SQLAlchemy import failed: {e}")
        return False
    
    try:
        import flask_socketio
        print(f"✅ Flask-SocketIO imported")
    except ImportError as e:
        print(f"❌ Flask-SocketIO import failed: {e}")
        return False
    
    try:
        import werkzeug
        print(f"✅ Werkzeug {werkzeug.__version__} imported")
    except ImportError as e:
        print(f"❌ Werkzeug import failed: {e}")
        return False
    
    return True

def test_app_import():
    """Test app import"""
    try:
        from models.mvp_models import db, User, Club, Event
        print("✅ Models imported successfully")
    except ImportError as e:
        print(f"❌ Models import failed: {e}")
        return False
    
    try:
        from app_mvp import create_app
        print("✅ App factory imported successfully")
        
        app, socketio = create_app()
        print("✅ App created successfully")
        
        with app.app_context():
            print("✅ App context works")
        
        return True
    except Exception as e:
        print(f"❌ App creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database():
    """Test database setup"""
    try:
        from app_mvp import create_app
        from models.mvp_models import db, User
        
        app, socketio = create_app()
        
        with app.app_context():
            # Test database connection
            db.create_all()
            print("✅ Database tables created")
            
            # Test user creation
            admin_count = User.query.filter_by(username='admin').count()
            print(f"✅ Admin users in database: {admin_count}")
            
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🧪 Testing ClubHub MVP Setup")
    print("=" * 40)
    
    tests = [
        ("Python Version", test_python_version),
        ("Required Imports", test_imports),
        ("App Import", test_app_import),
        ("Database Setup", test_database),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Testing {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 40)
    print("📊 Test Results:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 All tests passed! ClubHub MVP is ready to run.")
        print("\n🚀 To start the application:")
        print("   python app_mvp.py")
        print("\n🌐 Then visit: http://localhost:5000")
        print("🔐 Login credentials:")
        print("   Admin: admin / admin123")
        print("   Manager: manager / manager123")
        print("   Member: member / member123")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues before running the app.")
        print("\n💡 Common fixes:")
        print("   - Install dependencies: pip install -r requirements.txt")
        print("   - Check Python version (3.8+ required)")
        print("   - Ensure all files are in the correct location")

if __name__ == "__main__":
    main()
