# ClubHub MVP - Deployment Guide

## 🚀 Quick Start (Local Development)

### Prerequisites
- Python 3.8+
- PostgreSQL (optional, SQLite works for development)
- Git

### 1. Clone and Setup
```bash
git clone <your-repo>
cd clubhub
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Configuration
Create `.env` file:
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

### 3. Initialize Database
```bash
python app_mvp.py
```

### 4. Access the Application
- **URL**: http://localhost:5000
- **Admin**: admin / admin123
- **Manager**: manager / manager123
- **Member**: member / member123

## 🐳 Docker Deployment

### 1. Build Docker Image
```bash
docker build -t clubhub-mvp .
```

### 2. Run with Docker Compose
```bash
docker-compose up -d
```

This will start:
- ClubHub MVP application
- PostgreSQL database
- Redis (for future caching)

## ☁️ Cloud Deployment

### Heroku Deployment

1. **Install Heroku CLI**
```bash
# Install Heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh
```

2. **Create Heroku App**
```bash
heroku create clubhub-mvp-your-name
heroku addons:create heroku-postgresql:hobby-dev
```

3. **Set Environment Variables**
```bash
heroku config:set SECRET_KEY=your-production-secret-key
heroku config:set FLASK_ENV=production
heroku config:set RAZORPAY_KEY_ID=your_razorpay_key
heroku config:set RAZORPAY_KEY_SECRET=your_razorpay_secret
heroku config:set STRIPE_SECRET_KEY=your_stripe_secret
heroku config:set JWT_SECRET_KEY=your-jwt-secret
```

4. **Deploy**
```bash
git add .
git commit -m "Deploy ClubHub MVP"
git push heroku main
```

5. **Initialize Database**
```bash
heroku run python -c "
from app_mvp import create_app
from models.mvp_models import db
app, socketio = create_app()
with app.app_context():
    db.create_all()
    print('Database initialized')
"
```

### AWS EC2 Deployment

1. **Launch EC2 Instance**
   - Ubuntu 20.04 LTS
   - t2.micro (free tier)
   - Security Group: Allow HTTP (80), HTTPS (443), SSH (22)

2. **Setup Server**
```bash
# Connect to EC2
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3 python3-pip python3-venv nginx postgresql postgresql-contrib -y

# Clone repository
git clone <your-repo>
cd clubhub
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

3. **Setup PostgreSQL**
```bash
sudo -u postgres psql
CREATE DATABASE clubhub_mvp;
CREATE USER clubhub WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE clubhub_mvp TO clubhub;
\q
```

4. **Configure Environment**
```bash
# Create .env file
cat > .env << EOF
SECRET_KEY=your-production-secret-key
FLASK_ENV=production
DATABASE_URL=postgresql://clubhub:your-password@localhost/clubhub_mvp
RAZORPAY_KEY_ID=your_razorpay_key
RAZORPAY_KEY_SECRET=your_razorpay_secret
STRIPE_SECRET_KEY=your_stripe_secret
JWT_SECRET_KEY=your-jwt-secret
EOF
```

5. **Setup Gunicorn Service**
```bash
sudo tee /etc/systemd/system/clubhub.service > /dev/null <<EOF
[Unit]
Description=ClubHub MVP
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/clubhub
Environment="PATH=/home/ubuntu/clubhub/venv/bin"
ExecStart=/home/ubuntu/clubhub/venv/bin/gunicorn --workers 3 --bind unix:clubhub.sock -m 007 app_mvp:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl start clubhub
sudo systemctl enable clubhub
```

6. **Configure Nginx**
```bash
sudo tee /etc/nginx/sites-available/clubhub > /dev/null <<EOF
server {
    listen 80;
    server_name your-domain.com;

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/ubuntu/clubhub/clubhub.sock;
    }

    location /socket.io {
        include proxy_params;
        proxy_http_version 1.1;
        proxy_buffering off;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "Upgrade";
        proxy_pass http://unix:/home/ubuntu/clubhub/clubhub.sock;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/clubhub /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

## 🔧 Production Configuration

### Environment Variables
```env
# Production Settings
SECRET_KEY=complex-random-secret-key
FLASK_ENV=production
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Payment Gateways (Live Keys)
RAZORPAY_KEY_ID=rzp_live_your_key
RAZORPAY_KEY_SECRET=your_live_secret
STRIPE_SECRET_KEY=sk_live_your_secret
STRIPE_PUBLISHABLE_KEY=pk_live_your_key

# Security
JWT_SECRET_KEY=complex-jwt-secret
```

### Database Migration
```bash
# Initialize Flask-Migrate
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### SSL Certificate (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## 📊 Monitoring & Maintenance

### Health Check
```bash
curl http://your-domain.com/api/health
```

### Log Monitoring
```bash
# Application logs
sudo journalctl -u clubhub -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Database Backup
```bash
# Backup
pg_dump clubhub_mvp > backup_$(date +%Y%m%d).sql

# Restore
psql clubhub_mvp < backup_20240101.sql
```

## 🔐 Security Checklist

- [ ] Use strong SECRET_KEY and JWT_SECRET_KEY
- [ ] Enable HTTPS with SSL certificate
- [ ] Configure firewall (UFW on Ubuntu)
- [ ] Regular security updates
- [ ] Database connection encryption
- [ ] Rate limiting on API endpoints
- [ ] Input validation and sanitization
- [ ] Regular backups

## 📈 Scaling Considerations

### Database Optimization
- Add database indexes for frequently queried fields
- Use connection pooling
- Consider read replicas for high traffic

### Application Scaling
- Use multiple Gunicorn workers
- Implement Redis for session storage
- Add CDN for static assets
- Consider load balancer for multiple instances

### Monitoring
- Set up application monitoring (Sentry, New Relic)
- Database performance monitoring
- Server resource monitoring
- Error tracking and alerting

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Error**
   ```bash
   # Check PostgreSQL status
   sudo systemctl status postgresql
   
   # Check connection
   psql -h localhost -U clubhub -d clubhub_mvp
   ```

2. **Permission Denied**
   ```bash
   # Fix file permissions
   sudo chown -R ubuntu:www-data /home/ubuntu/clubhub
   sudo chmod -R 755 /home/ubuntu/clubhub
   ```

3. **Gunicorn Not Starting**
   ```bash
   # Check service status
   sudo systemctl status clubhub
   
   # View logs
   sudo journalctl -u clubhub -n 50
   ```

4. **Nginx 502 Error**
   ```bash
   # Check if Gunicorn socket exists
   ls -la /home/ubuntu/clubhub/clubhub.sock
   
   # Test Nginx configuration
   sudo nginx -t
   ```

## 📞 Support

For deployment issues or questions:
- Check the logs first
- Verify environment variables
- Ensure all services are running
- Test database connectivity

## 🎯 Next Steps

After successful deployment:
1. Set up monitoring and alerting
2. Configure automated backups
3. Implement CI/CD pipeline
4. Add performance monitoring
5. Plan for scaling based on usage

---

**ClubHub MVP** - Your complete club management solution is now ready for production! 🚀
