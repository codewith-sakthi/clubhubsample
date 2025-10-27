# ClubHub SaaS - Deployment Guide

## 🚀 Production Deployment Options

### Option 1: AWS Deployment (Recommended)

#### Infrastructure Components
- **EC2 Instances**: Application servers (t3.medium or larger)
- **RDS PostgreSQL**: Managed database service
- **ElastiCache Redis**: Managed Redis for caching
- **Application Load Balancer**: Traffic distribution
- **S3**: File storage for uploads and static assets
- **CloudFront**: CDN for global content delivery
- **Route 53**: DNS management
- **Certificate Manager**: SSL certificates

#### Step-by-Step AWS Deployment

##### 1. **Set up AWS Infrastructure**

```bash
# Install AWS CLI
pip install awscli
aws configure

# Create VPC and subnets
aws ec2 create-vpc --cidr-block 10.0.0.0/16
aws ec2 create-subnet --vpc-id vpc-xxx --cidr-block 10.0.1.0/24
aws ec2 create-subnet --vpc-id vpc-xxx --cidr-block 10.0.2.0/24

# Create security groups
aws ec2 create-security-group --group-name clubhub-web --description "ClubHub Web Servers"
aws ec2 create-security-group --group-name clubhub-db --description "ClubHub Database"
```

##### 2. **Launch RDS PostgreSQL**

```bash
aws rds create-db-instance \
    --db-instance-identifier clubhub-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --master-username clubhub_admin \
    --master-user-password your-secure-password \
    --allocated-storage 20 \
    --vpc-security-group-ids sg-xxx \
    --db-subnet-group-name clubhub-db-subnet-group
```

##### 3. **Launch ElastiCache Redis**

```bash
aws elasticache create-cache-cluster \
    --cache-cluster-id clubhub-redis \
    --cache-node-type cache.t3.micro \
    --engine redis \
    --num-cache-nodes 1 \
    --security-group-ids sg-xxx
```

##### 4. **Deploy Application with Docker**

```bash
# Build and push to ECR
aws ecr create-repository --repository-name clubhub-saas
docker build -t clubhub-saas .
docker tag clubhub-saas:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/clubhub-saas:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/clubhub-saas:latest

# Launch EC2 instances with Docker
aws ec2 run-instances \
    --image-id ami-0abcdef1234567890 \
    --count 2 \
    --instance-type t3.medium \
    --key-name your-key-pair \
    --security-group-ids sg-xxx \
    --subnet-id subnet-xxx \
    --user-data file://user-data.sh
```

##### 5. **Set up Load Balancer**

```bash
aws elbv2 create-load-balancer \
    --name clubhub-alb \
    --subnets subnet-xxx subnet-yyy \
    --security-groups sg-xxx

aws elbv2 create-target-group \
    --name clubhub-targets \
    --protocol HTTP \
    --port 5000 \
    --vpc-id vpc-xxx
```

### Option 2: Google Cloud Platform (GCP)

#### Infrastructure Components
- **Compute Engine**: VM instances
- **Cloud SQL**: Managed PostgreSQL
- **Memorystore**: Managed Redis
- **Cloud Load Balancing**: Traffic distribution
- **Cloud Storage**: File storage
- **Cloud CDN**: Content delivery
- **Cloud DNS**: DNS management

#### GCP Deployment Commands

```bash
# Set up project
gcloud config set project your-project-id

# Create VPC
gcloud compute networks create clubhub-vpc --subnet-mode regional

# Create Cloud SQL instance
gcloud sql instances create clubhub-db \
    --database-version POSTGRES_13 \
    --tier db-f1-micro \
    --region us-central1

# Create Redis instance
gcloud redis instances create clubhub-redis \
    --size 1 \
    --region us-central1

# Deploy with Cloud Run (serverless option)
gcloud run deploy clubhub-saas \
    --image gcr.io/your-project/clubhub-saas \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated
```

### Option 3: DigitalOcean (Cost-Effective)

#### Infrastructure Components
- **Droplets**: Virtual machines
- **Managed Database**: PostgreSQL cluster
- **Managed Redis**: Redis cluster
- **Load Balancer**: Traffic distribution
- **Spaces**: Object storage (S3-compatible)

#### DigitalOcean Deployment

```bash
# Install doctl
snap install doctl

# Create droplets
doctl compute droplet create clubhub-web-1 \
    --size s-2vcpu-2gb \
    --image ubuntu-20-04-x64 \
    --region nyc1 \
    --ssh-keys your-ssh-key-id

# Create managed database
doctl databases create clubhub-db \
    --engine pg \
    --version 13 \
    --size db-s-1vcpu-1gb \
    --region nyc1

# Create load balancer
doctl compute load-balancer create \
    --name clubhub-lb \
    --forwarding-rules entry_protocol:http,entry_port:80,target_protocol:http,target_port:5000 \
    --region nyc1
```

## 🐳 Docker Deployment

### Local Development Setup

```bash
# Clone repository
git clone https://github.com/your-org/clubhub-saas.git
cd clubhub-saas

# Create environment file
cp .env.example .env
# Edit .env with your configuration

# Start services
docker-compose up -d

# Run database migrations
docker-compose exec web flask db upgrade

# Create initial data
docker-compose exec web python create_initial_data.py
```

### Production Docker Setup

```bash
# Production docker-compose
docker-compose -f docker-compose.prod.yml up -d

# Scale web services
docker-compose -f docker-compose.prod.yml up -d --scale web=3

# Monitor logs
docker-compose logs -f web
```

## ⚙️ Environment Configuration

### Required Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/clubhub_saas

# Redis
REDIS_URL=redis://user:pass@host:6379/0

# Flask
SECRET_KEY=your-super-secret-key
JWT_SECRET_KEY=your-jwt-secret-key
FLASK_ENV=production

# Payment Gateways
RAZORPAY_KEY_ID=rzp_live_xxxxx
RAZORPAY_KEY_SECRET=xxxxx
STRIPE_SECRET_KEY=sk_live_xxxxx

# WhatsApp Business API
WHATSAPP_ACCESS_TOKEN=xxxxx
WHATSAPP_PHONE_NUMBER_ID=xxxxx

# Email
EMAIL_USER=noreply@clubhub.com
EMAIL_PASSWORD=app-specific-password

# File Storage
AWS_ACCESS_KEY_ID=xxxxx
AWS_SECRET_ACCESS_KEY=xxxxx
AWS_S3_BUCKET=clubhub-uploads

# Monitoring
SENTRY_DSN=https://xxxxx@sentry.io/xxxxx
```

## 🔧 CI/CD Pipeline

### GitHub Actions Workflow

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          pytest tests/

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to AWS
        run: |
          # Your deployment script
          ./deploy.sh
```

### Deployment Script

```bash
#!/bin/bash
# deploy.sh

set -e

echo "Starting deployment..."

# Build Docker image
docker build -t clubhub-saas:latest .

# Tag for registry
docker tag clubhub-saas:latest $ECR_REGISTRY/clubhub-saas:latest

# Push to registry
docker push $ECR_REGISTRY/clubhub-saas:latest

# Update ECS service
aws ecs update-service \
    --cluster clubhub-cluster \
    --service clubhub-service \
    --force-new-deployment

echo "Deployment completed!"
```

## 📊 Monitoring & Logging

### Application Monitoring

```python
# Add to app_saas.py
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn=os.environ.get('SENTRY_DSN'),
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)
```

### Prometheus Metrics

```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)
metrics.info('app_info', 'Application info', version='1.0.0')
```

### Log Configuration

```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/clubhub.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

## 🔒 Security Configuration

### SSL/TLS Setup

```nginx
# nginx.conf
server {
    listen 443 ssl http2;
    server_name clubhub.com;
    
    ssl_certificate /etc/nginx/ssl/clubhub.crt;
    ssl_certificate_key /etc/nginx/ssl/clubhub.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    
    location / {
        proxy_pass http://web:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Database Security

```sql
-- Create read-only user for analytics
CREATE USER analytics_user WITH PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE clubhub_saas TO analytics_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytics_user;

-- Enable row-level security
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
CREATE POLICY org_isolation ON organizations FOR ALL TO app_user USING (id = current_setting('app.current_org_id')::uuid);
```

## 🚨 Backup & Disaster Recovery

### Database Backups

```bash
# Automated backup script
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)

pg_dump $DATABASE_URL > $BACKUP_DIR/clubhub_$DATE.sql
aws s3 cp $BACKUP_DIR/clubhub_$DATE.sql s3://clubhub-backups/

# Keep only last 30 days
find $BACKUP_DIR -name "clubhub_*.sql" -mtime +30 -delete
```

### Redis Backups

```bash
# Redis backup
redis-cli --rdb /backups/redis_backup_$(date +%Y%m%d).rdb
aws s3 cp /backups/redis_backup_$(date +%Y%m%d).rdb s3://clubhub-backups/redis/
```

## 📈 Performance Optimization

### Database Optimization

```sql
-- Add indexes for common queries
CREATE INDEX idx_clubs_org_id ON clubs(organization_id) WHERE is_active = true;
CREATE INDEX idx_events_club_start ON events(club_id, start_datetime);
CREATE INDEX idx_users_org_email ON users(organization_id, email) WHERE is_active = true;

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM events WHERE club_id = $1 AND start_datetime > NOW();
```

### Caching Strategy

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@cache.memoize(timeout=300)
def get_club_stats(club_id):
    # Expensive computation
    return stats
```

### CDN Configuration

```python
# Static file serving
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename, 
                             cache_timeout=31536000)  # 1 year cache
```

This comprehensive deployment guide provides multiple options for deploying ClubHub SaaS in production environments with proper security, monitoring, and scalability considerations.
