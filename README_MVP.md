# ClubHub MVP - Complete Club Management System

A comprehensive Flask-based club management platform with role-based access control, event management, payment processing, and real-time chat functionality.

## 🌟 Overview

ClubHub MVP is a launch-ready club management system that provides everything needed to manage clubs effectively. From member management to event planning, payment processing to real-time communication, ClubHub offers a complete solution.

## ✨ Features

### 🔐 Authentication & Authorization
- **Role-Based Access Control**: Admin, Manager, Member, Guest roles
- **Secure Authentication**: Password hashing, session management
- **User Profiles**: Complete profile management system

### 👥 Club Management
- **Create & Manage Clubs**: Full CRUD operations
- **Member Management**: Join/leave clubs, role assignments
- **Club Categories**: Technology, Sports, Arts, Music, etc.
- **Privacy Controls**: Public/private clubs, approval requirements

### 📅 Event Management
- **Event Creation**: Full event lifecycle management
- **RSVP System**: Track event attendance
- **Paid Events**: Ticket pricing and payment integration
- **Event Analytics**: Attendance tracking and reporting

### 💳 Payment Processing
- **Multiple Gateways**: Razorpay and Stripe integration
- **Event Tickets**: Seamless ticket purchasing
- **Subscription Plans**: Basic, Premium, Enterprise tiers
- **Payment History**: Complete transaction tracking

### 💬 Real-time Chat
- **WebSocket Communication**: Instant messaging
- **Club Chat Rooms**: Dedicated chat for each club
- **Message History**: Persistent chat storage
- **Typing Indicators**: Real-time user activity

### 📊 Analytics Dashboard
- **Member Analytics**: Growth tracking and insights
- **Event Analytics**: Attendance and engagement metrics
- **Revenue Analytics**: Payment and subscription tracking
- **Role-based Views**: Different dashboards for different roles

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 2.3.3
- **Database**: PostgreSQL (production) / SQLite (development)
- **ORM**: SQLAlchemy with Flask-SQLAlchemy
- **Authentication**: Werkzeug password hashing, session-based auth
- **Real-time**: Flask-SocketIO for WebSocket communication
- **Payments**: Razorpay and Stripe integration
- **Migration**: Flask-Migrate for database versioning

### Frontend
- **Templates**: Flask Jinja2 templates
- **CSS Framework**: Bootstrap 5
- **Icons**: Font Awesome 6
- **JavaScript**: Vanilla JS with Socket.IO client
- **Responsive**: Mobile-first responsive design

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL (optional, SQLite works for development)
- Git

### Installation
```bash
# Clone the repository
git clone <your-repository-url>
cd clubhub

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables (optional)
cp .env.example .env
# Edit .env with your configuration

# Run the application
python app_mvp.py
```

### Access the Application
- **URL**: http://localhost:5000
- **Admin Login**: admin / admin123
- **Manager Login**: manager / manager123
- **Member Login**: member / member123

## 📁 Project Structure

```
clubhub/
├── app_mvp.py              # Main Flask application
├── models/
│   └── mvp_models.py       # Database models
├── routes/
│   ├── auth.py             # Authentication routes
│   ├── clubs.py            # Club management routes
│   ├── events.py           # Event management routes
│   ├── payments.py         # Payment processing routes
│   ├── analytics.py        # Analytics dashboard routes
│   └── chat.py             # Chat functionality routes
├── services/
│   ├── payment_service_mvp.py  # Payment service
│   └── chat_service.py         # Chat service
├── templates/
│   ├── base.html           # Base template
│   ├── index.html          # Landing page
│   ├── dashboard.html      # User dashboard
│   └── ...                 # Other templates
├── requirements.txt        # Python dependencies
├── DEPLOYMENT_MVP.md       # Deployment guide
└── README_MVP.md          # This file
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file with the following variables:

```env
# Basic Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
DATABASE_URL=sqlite:///clubhub_mvp.db

# Payment Gateways (Test Mode)
RAZORPAY_KEY_ID=your_razorpay_test_key
RAZORPAY_KEY_SECRET=your_razorpay_test_secret
STRIPE_SECRET_KEY=sk_test_your_stripe_secret
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key
```

### Database Configuration
- **Development**: SQLite (default)
- **Production**: PostgreSQL (recommended)

To use PostgreSQL:
```env
DATABASE_URL=postgresql://username:password@localhost/clubhub_mvp
```

## 📊 Database Models

### Core Models
- **User**: User accounts with role-based permissions
- **Club**: Club entities with member management
- **Event**: Events with RSVP and ticketing
- **Payment**: Payment transactions and history
- **Subscription**: Subscription plans and billing
- **ChatRoom**: Chat rooms for clubs
- **ChatMessage**: Chat messages with history

### Relationships
- Users can join multiple clubs
- Clubs can have multiple events
- Events can have multiple attendees
- Payments are linked to users and events
- Chat rooms are associated with clubs

## 🎯 User Roles & Permissions

### Admin
- Full system access
- User management
- Revenue analytics
- System configuration

### Manager
- Create and manage clubs
- Event management
- Club analytics
- Member management

### Member
- Join clubs
- Attend events
- Participate in chat
- View basic analytics

### Guest
- Browse public clubs
- View public events
- Limited access

## 💰 Payment Integration

### Supported Gateways
- **Razorpay**: Primary gateway for Indian market
- **Stripe**: International payments

### Payment Types
- **Event Tickets**: One-time payments for events
- **Subscriptions**: Recurring payments for premium features

### Test Credentials
Use test API keys for development and testing.

## 💬 Real-time Chat

### Features
- **Club Chat Rooms**: Each club has a dedicated chat room
- **Real-time Messaging**: Instant message delivery
- **Message History**: Persistent chat storage
- **User Presence**: Online/offline status
- **Typing Indicators**: Real-time typing status

### WebSocket Events
- `connect/disconnect`: User connection management
- `join_club_chat`: Join club chat room
- `send_message`: Send chat message
- `typing_start/stop`: Typing indicators

## 📈 Analytics & Reporting

### Dashboard Metrics
- **User Growth**: New registrations over time
- **Club Activity**: Member engagement metrics
- **Event Performance**: Attendance and revenue
- **Payment Analytics**: Transaction success rates

### Role-based Analytics
- **Admin**: System-wide analytics and revenue
- **Manager**: Club-specific metrics
- **Member**: Personal activity summary

## 🚀 Deployment

### Local Development
```bash
python app_mvp.py
```

### Production Deployment
See [DEPLOYMENT_MVP.md](DEPLOYMENT_MVP.md) for detailed deployment instructions including:
- Docker deployment
- Heroku deployment
- AWS EC2 deployment
- SSL configuration
- Database setup

### Docker Deployment
```bash
# Build image
docker build -t clubhub-mvp .

# Run with Docker Compose
docker-compose up -d
```

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
pytest

# Run with coverage
pytest --cov=app_mvp
```

## 🔒 Security Features

- **Password Hashing**: Werkzeug secure password hashing
- **Session Management**: Secure session handling
- **Input Validation**: Form and API input validation
- **SQL Injection Protection**: SQLAlchemy ORM protection
- **XSS Protection**: Template auto-escaping
- **CSRF Protection**: Form token validation

## 📱 Mobile Responsiveness

- **Bootstrap 5**: Mobile-first responsive framework
- **Touch-friendly**: Optimized for mobile interactions
- **Progressive Enhancement**: Works on all devices
- **Fast Loading**: Optimized assets and minimal dependencies

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Make your changes
4. Add tests for new functionality
5. Commit your changes (`git commit -m 'Add new feature'`)
6. Push to the branch (`git push origin feature/new-feature`)
7. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Getting Help
- Check the [DEPLOYMENT_MVP.md](DEPLOYMENT_MVP.md) for deployment issues
- Review the code documentation for implementation details
- Create an issue for bugs or feature requests

### Common Issues
1. **Database Connection**: Ensure PostgreSQL is running and credentials are correct
2. **Payment Integration**: Verify API keys are set correctly
3. **WebSocket Issues**: Check if port 5000 is available
4. **Permission Errors**: Ensure proper file permissions

## 🎯 Future Enhancements

### Phase 2 Features
- [ ] React.js frontend migration
- [ ] Mobile app (React Native/PWA)
- [ ] Advanced analytics with charts
- [ ] Email notifications
- [ ] File upload and sharing
- [ ] Calendar integration
- [ ] Multi-language support

### Scalability Improvements
- [ ] Redis caching layer
- [ ] Database connection pooling
- [ ] CDN integration
- [ ] Load balancing
- [ ] Microservices architecture

---

**ClubHub MVP** - Your complete club management solution! 🚀

Built with ❤️ using Flask, SQLAlchemy, and modern web technologies.
