"""
ClubHub SaaS - Main Application
Multi-tenant Flask application with JWT authentication and RBAC
"""

from flask import Flask, request, jsonify, g
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, get_jwt
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
import os
from datetime import datetime, timedelta, timezone
import redis
from functools import wraps

# Import models
from models.saas_models import db, Organization, User, Club, Event, UserRole, SubscriptionPlan

def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Configuration
    app.config.update({
        'SECRET_KEY': os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production'),
        'SQLALCHEMY_DATABASE_URI': os.environ.get('DATABASE_URL', 'postgresql://user:pass@localhost/clubhub_saas'),
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'JWT_SECRET_KEY': os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production'),
        'JWT_ACCESS_TOKEN_EXPIRES': timedelta(hours=24),
        'JWT_REFRESH_TOKEN_EXPIRES': timedelta(days=30),
        'REDIS_URL': os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
        'CACHE_TYPE': 'redis',
        'CACHE_REDIS_URL': os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
        'RATELIMIT_STORAGE_URL': os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
    })
    
    # Initialize extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    jwt = JWTManager(app)
    cors = CORS(app, origins=['http://localhost:3000', 'https://yourdomain.com'])
    cache = Cache(app)
    
    # Rate limiting
    limiter = Limiter(
        app,
        key_func=get_remote_address,
        default_limits=["1000 per hour"]
    )
    
    # JWT Configuration
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        """Check if JWT token is revoked"""
        jti = jwt_payload['jti']
        # Check Redis for revoked tokens
        try:
            redis_client = redis.from_url(app.config['REDIS_URL'])
            return redis_client.get(f"revoked_token:{jti}") is not None
        except:
            return False
    
    @jwt.additional_claims_loader
    def add_claims_to_access_token(identity):
        """Add additional claims to JWT token"""
        user = User.query.get(identity)
        if user:
            return {
                'role': user.role.value,
                'organization_id': str(user.organization_id),
                'permissions': user.permissions or {}
            }
        return {}
    
    # Multi-tenant middleware
    @app.before_request
    def load_organization():
        """Load organization context from subdomain or header"""
        g.organization = None
        g.user = None
        
        # Get organization from subdomain or header
        host = request.headers.get('Host', '')
        org_slug = request.headers.get('X-Organization-Slug')
        
        if not org_slug and '.' in host:
            # Extract subdomain
            subdomain = host.split('.')[0]
            if subdomain != 'www' and subdomain != 'api':
                org_slug = subdomain
        
        if org_slug:
            g.organization = Organization.query.filter_by(slug=org_slug, is_active=True).first()
    
    # Authentication decorators
    def require_auth(f):
        """Require valid JWT token"""
        @wraps(f)
        @jwt_required()
        def decorated_function(*args, **kwargs):
            user_id = get_jwt_identity()
            g.user = User.query.get(user_id)
            if not g.user or not g.user.is_active:
                return jsonify({'error': 'User not found or inactive'}), 401
            return f(*args, **kwargs)
        return decorated_function
    
    def require_role(required_roles):
        """Require specific user roles"""
        def decorator(f):
            @wraps(f)
            @require_auth
            def decorated_function(*args, **kwargs):
                if isinstance(required_roles, str):
                    roles = [required_roles]
                else:
                    roles = required_roles
                
                user_roles = [g.user.role.value]
                if not any(role in user_roles for role in roles):
                    return jsonify({'error': 'Insufficient permissions'}), 403
                return f(*args, **kwargs)
            return decorated_function
        return decorator
    
    def require_organization():
        """Require valid organization context"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                if not g.organization:
                    return jsonify({'error': 'Organization not found'}), 404
                return f(*args, **kwargs)
            return decorated_function
        return decorator
    
    # API Response helpers
    def success_response(data=None, message="Success", status_code=200):
        """Standard success response"""
        response = {
            'success': True,
            'message': message,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
        if data is not None:
            response['data'] = data
        return jsonify(response), status_code
    
    def error_response(message="Error", status_code=400, errors=None):
        """Standard error response"""
        response = {
            'success': False,
            'message': message,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
        if errors:
            response['errors'] = errors
        return jsonify(response), status_code
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        """Health check endpoint"""
        return success_response({'status': 'healthy', 'version': '1.0.0'})
    
    # Authentication endpoints
    @app.route('/api/auth/register', methods=['POST'])
    @limiter.limit("5 per minute")
    @require_organization()
    def register():
        """User registration"""
        data = request.get_json()
        
        # Validation
        required_fields = ['username', 'email', 'password', 'first_name', 'last_name']
        for field in required_fields:
            if not data.get(field):
                return error_response(f'{field} is required', 400)
        
        # Check if user exists
        existing_user = User.query.filter_by(
            organization_id=g.organization.id,
            email=data['email']
        ).first()
        
        if existing_user:
            return error_response('User already exists', 409)
        
        # Create user
        user = User(
            organization_id=g.organization.id,
            username=data['username'],
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            role=UserRole.CLUB_MEMBER
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=str(user.id))
        
        return success_response({
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role.value
            },
            'access_token': access_token
        }, 'Registration successful', 201)
    
    @app.route('/api/auth/login', methods=['POST'])
    @limiter.limit("10 per minute")
    @require_organization()
    def login():
        """User login"""
        data = request.get_json()
        
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return error_response('Email and password are required', 400)
        
        # Find user
        user = User.query.filter_by(
            organization_id=g.organization.id,
            email=email,
            is_active=True
        ).first()
        
        if not user or not user.check_password(password):
            return error_response('Invalid credentials', 401)
        
        # Update last login
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=str(user.id))
        
        return success_response({
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role.value
            },
            'access_token': access_token
        }, 'Login successful')
    
    @app.route('/api/auth/logout', methods=['POST'])
    @require_auth
    def logout():
        """User logout - revoke token"""
        jti = get_jwt()['jti']
        try:
            redis_client = redis.from_url(app.config['REDIS_URL'])
            redis_client.setex(f"revoked_token:{jti}", 
                             app.config['JWT_ACCESS_TOKEN_EXPIRES'], "true")
        except:
            pass  # If Redis is down, token will expire naturally
        
        return success_response(message='Logged out successfully')
    
    @app.route('/api/auth/me', methods=['GET'])
    @require_auth
    def get_current_user():
        """Get current user info"""
        return success_response({
            'id': str(g.user.id),
            'username': g.user.username,
            'email': g.user.email,
            'full_name': g.user.full_name,
            'role': g.user.role.value,
            'organization': {
                'id': str(g.organization.id),
                'name': g.organization.name,
                'slug': g.organization.slug
            } if g.organization else None
        })
    
    # Club management endpoints
    @app.route('/api/clubs', methods=['GET'])
    @require_auth
    @require_organization()
    def get_clubs():
        """Get clubs for organization"""
        clubs = Club.query.filter_by(
            organization_id=g.organization.id,
            is_active=True
        ).all()
        
        clubs_data = []
        for club in clubs:
            clubs_data.append({
                'id': str(club.id),
                'name': club.name,
                'slug': club.slug,
                'description': club.description,
                'category': club.category,
                'member_count': club.member_count,
                'logo_url': club.logo_url,
                'is_public': club.is_public
            })
        
        return success_response(clubs_data)
    
    @app.route('/api/clubs', methods=['POST'])
    @require_role(['club_admin', 'super_admin'])
    @require_organization()
    def create_club():
        """Create new club"""
        data = request.get_json()
        
        # Validation
        if not data.get('name'):
            return error_response('Club name is required', 400)
        
        # Check subscription limits
        current_club_count = Club.query.filter_by(
            organization_id=g.organization.id,
            is_active=True
        ).count()
        
        if current_club_count >= g.organization.max_clubs:
            return error_response('Club limit reached for your subscription plan', 403)
        
        # Create club
        club = Club(
            organization_id=g.organization.id,
            name=data['name'],
            slug=data.get('slug', data['name'].lower().replace(' ', '-')),
            description=data.get('description'),
            category=data.get('category'),
            is_public=data.get('is_public', True)
        )
        
        db.session.add(club)
        db.session.commit()
        
        return success_response({
            'id': str(club.id),
            'name': club.name,
            'slug': club.slug,
            'description': club.description,
            'category': club.category
        }, 'Club created successfully', 201)
    
    # Register blueprints for additional routes
    from routes.events import events_bp
    from routes.payments import payments_bp
    from routes.analytics import analytics_bp
    
    app.register_blueprint(events_bp, url_prefix='/api/events')
    app.register_blueprint(payments_bp, url_prefix='/api/payments')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    
    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
