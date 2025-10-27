#!/usr/bin/env python3
"""
Simple test to verify Flask setup
"""

from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return '''
    <h1>🎉 ClubHub MVP Test Server</h1>
    <p>✅ Flask is working!</p>
    <p>✅ Python is working!</p>
    <p>✅ Server is running on port 5000!</p>
    <hr>
    <p><strong>Next step:</strong> Run the full ClubHub MVP application</p>
    <p><code>python app_mvp.py</code></p>
    '''

if __name__ == '__main__':
    print("🚀 Starting simple test server...")
    print("🌐 Visit: http://localhost:5000")
    print("💡 Press Ctrl+C to stop")
    app.run(debug=True, host='0.0.0.0', port=5000)
