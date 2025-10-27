#!/usr/bin/env python3

print("Testing app import...")

try:
    from flask import Flask
    print("✓ Flask imported successfully")
except Exception as e:
    print(f"✗ Flask import failed: {e}")
    exit(1)

try:
    from models import db
    print("✓ Models imported successfully")
except Exception as e:
    print(f"✗ Models import failed: {e}")

try:
    from models.user import User
    print("✓ User model imported successfully")
except Exception as e:
    print(f"✗ User model import failed: {e}")

try:
    from app import app
    print("✓ App imported successfully")
    
    print("Starting Flask app on port 5000...")
    app.run(debug=True, host='0.0.0.0', port=5000)
    
except Exception as e:
    print(f"✗ App import/run failed: {e}")
    import traceback
    traceback.print_exc()
