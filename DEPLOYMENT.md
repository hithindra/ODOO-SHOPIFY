# Production Deployment Guide

## Overview

This guide covers deploying the ERP agent system to production with high availability, monitoring, and security.

---

## Architecture Decisions

### Deployment Pattern: Microservices

```
┌─────────────────────────────────────────────────────────┐
│                   Load Balancer (ALB/nginx)             │
└────────────┬────────────────────────────────────────────┘
             │
             ├──────► Webhook Service (Flask + Gunicorn)
             │         - Handles Shopify webhooks
             │         - Validates HMAC
             │         - Publishes to queue
             │
             ├──────► Agent Worker (Celery)
             │         - Processes orders
             │         - Determines fulfillment
             │         - Calls Odoo API
             │
             └──────► Monitoring (Prometheus + Grafana)
                      - Metrics collection
                      - Alerting
                      - Dashboards
```

---

## Infrastructure Requirements

### Compute
- **Webhook Service**: 2 vCPU, 4GB RAM (3+ replicas)
- **Agent Workers**: 2 vCPU, 4GB RAM (5+ replicas)
- **Redis**: 2 vCPU, 8GB RAM (managed service recommended)
- **PostgreSQL**: 4 vCPU, 16GB RAM (for webhook dedup)

### Network
- **Inbound**: HTTPS (443) for webhooks
- **Outbound**: HTTPS to Odoo, Shopify APIs
- **Internal**: Redis (6379), PostgreSQL (5432)

---

## Step 1: Containerization

### Dockerfile

```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY *.py .

# Create non-root user
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/health')"

# Default command (override in docker-compose)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "webhook_service:app"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  # Redis for Celery
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3

  # PostgreSQL for webhook dedup
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: erp_agent
      POSTGRES_USER: agent
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - postgres-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U agent"]
      interval: 10s
      timeout: 3s
      retries: 3

  # Webhook service
  webhook:
    build: .
    command: gunicorn --bind 0.0.0.0:5000 --workers 4 webhook_service:app
    ports:
      - "5000:5000"
    environment:
      - ODOO_URL=${ODOO_URL}
      - ODOO_DB=${ODOO_DB}
      - ODOO_USER=${ODOO_USER}
      - ODOO_PASSWORD=${ODOO_PASSWORD}
      - SHOPIFY_WEBHOOK_SECRET=${SHOPIFY_WEBHOOK_SECRET}
      - REDIS_URL=redis://redis:6379/0
      - DATABASE_URL=postgresql://agent:${DB_PASSWORD}@postgres:5432/erp_agent
    depends_on:
      - redis
      - postgres
    restart: unless-stopped

  # Celery worker
  worker:
    build: .
    command: celery -A tasks worker --loglevel=info --concurrency=4
    environment:
      - ODOO_URL=${ODOO_URL}
      - ODOO_DB=${ODOO_DB}
      - ODOO_USER=${ODOO_USER}
      - ODOO_PASSWORD=${ODOO_PASSWORD}
      - REDIS_URL=redis://redis:6379/0
      - DATABASE_URL=postgresql://agent:${DB_PASSWORD}@postgres:5432/erp_agent
    depends_on:
      - redis
      - postgres
    restart: unless-stopped
    deploy:
      replicas: 3

  # Prometheus
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    restart: unless-stopped

  # Grafana
  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
    volumes:
      - grafana-data:/var/lib/grafana
    restart: unless-stopped

volumes:
  redis-data:
  postgres-data:
  prometheus-data:
  grafana-data:
```

---

## Step 2: Production Flask App

Create `webhook_service.py`:

```python
#!/usr/bin/env python3
"""
Production Webhook Service
Handles Shopify webhooks with validation and queueing
"""

from flask import Flask, request, jsonify
import hmac
import hashlib
import os
from datetime import datetime
from celery import Celery

app = Flask(__name__)

# Celery configuration
celery = Celery(
    'tasks',
    broker=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('REDIS_URL', 'redis://localhost:6379/0')
)

# Shopify webhook secret
SHOPIFY_SECRET = os.getenv('SHOPIFY_WEBHOOK_SECRET', '').encode('utf-8')


def verify_shopify_webhook(data, hmac_header):
    """Verify Shopify HMAC signature"""
    computed_hmac = hmac.new(
        SHOPIFY_SECRET,
        data,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(computed_hmac, hmac_header)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/webhooks/shopify', methods=['POST'])
def handle_shopify_webhook():
    """
    Handle incoming Shopify webhook
    
    1. Verify HMAC
    2. Validate payload
    3. Queue for processing
    4. Return 200 immediately
    """
    
    # Get HMAC header
    hmac_header = request.headers.get('X-Shopify-Hmac-Sha256', '')
    
    # Verify signature
    if not verify_shopify_webhook(request.data, hmac_header):
        app.logger.warning('Invalid HMAC signature')
        return jsonify({'error': 'Invalid signature'}), 401
    
    # Get event type
    event_type = request.headers.get('X-Shopify-Topic', '')
    shop_domain = request.headers.get('X-Shopify-Shop-Domain', '')
    
    # Get payload
    payload = request.json
    
    # Queue for async processing
    task = process_order_task.delay(event_type, payload, shop_domain)
    
    app.logger.info(f'Queued webhook: {event_type} from {shop_domain}, task_id={task.id}')
    
    # Return 200 immediately
    return jsonify({
        'status': 'queued',
        'task_id': task.id,
        'event_type': event_type
    }), 200


@celery.task
def process_order_task(event_type, payload, shop_domain):
    """
    Celery task for processing orders
    
    Runs in worker process, not webhook service
    """
    from shopify_integration import ShopifyWebhookPayload
    from e2e_orchestrator import E2EOrchestrator
    
    # Create webhook object
    webhook = ShopifyWebhookPayload(
        event_type=event_type,
        payload=payload,
        received_at=datetime.now()
    )
    
    # Process through orchestrator
    orchestrator = E2EOrchestrator()
    result = orchestrator.process_shopify_webhook_to_odoo(webhook)
    
    return result


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

---

## Step 3: Prometheus Monitoring

Create `prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'webhook-service'
    static_configs:
      - targets: ['webhook:5000']
  
  - job_name: 'celery-workers'
    static_configs:
      - targets: ['worker:9090']
```

Add metrics to your application:

```python
from prometheus_client import Counter, Histogram, Gauge
import time

# Metrics
webhook_counter = Counter('webhooks_received_total', 'Total webhooks received', ['event_type'])
order_processing_time = Histogram('order_processing_seconds', 'Time to process order')
fulfillment_status = Counter('fulfillment_status_total', 'Fulfillment status', ['status'])

# In webhook handler
webhook_counter.labels(event_type=event_type).inc()

# In order processing
with order_processing_time.time():
    result = process_order(order)

fulfillment_status.labels(status=result['fulfillment']).inc()
```

---

## Step 4: Environment Configuration

Create `.env.production`:

```bash
# Odoo Configuration
ODOO_URL=https://erp.your-company.com
ODOO_DB=production
ODOO_USER=integration_api
ODOO_PASSWORD=your_secure_password_here

# Shopify Configuration
SHOPIFY_WEBHOOK_SECRET=your_shopify_secret_here

# Database
DB_PASSWORD=your_postgres_password_here

# Monitoring
GRAFANA_PASSWORD=your_grafana_password_here

# Application
FLASK_ENV=production
LOG_LEVEL=INFO
```

---

## Step 5: Deploy to AWS/Azure/GCP

### AWS ECS Example

```bash
# Build and push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com

docker build -t erp-agent .
docker tag erp-agent:latest YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/erp-agent:latest
docker push YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/erp-agent:latest

# Deploy via ECS task definition
aws ecs update-service --cluster production --service erp-agent-webhook --force-new-deployment
```

### Kubernetes Example

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: erp-agent-webhook
spec:
  replicas: 3
  selector:
    matchLabels:
      app: erp-agent-webhook
  template:
    metadata:
      labels:
        app: erp-agent-webhook
    spec:
      containers:
      - name: webhook
        image: your-registry/erp-agent:latest
        ports:
        - containerPort: 5000
        env:
        - name: ODOO_URL
          valueFrom:
            secretKeyRef:
              name: erp-secrets
              key: odoo-url
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 10
```

---

## Step 6: Security Hardening

### 1. Network Security
```bash
# Use VPC with private subnets
# Only expose webhook endpoint publicly
# Odoo connection through VPN/PrivateLink
```

### 2. Secrets Management
```bash
# Use AWS Secrets Manager / Azure Key Vault
# Rotate credentials every 90 days
# Never commit secrets to git
```

### 3. Rate Limiting
```python
from flask_limiter import Limiter

limiter = Limiter(
    app,
    key_func=lambda: request.headers.get('X-Shopify-Shop-Domain'),
    default_limits=["100 per minute"]
)

@app.route('/webhooks/shopify')
@limiter.limit("30 per minute")
def handle_webhook():
    # ...
```

### 4. Input Validation
```python
from pydantic import BaseModel, validator

class OrderPayload(BaseModel):
    order_id: str
    lines: List[OrderLine]
    
    @validator('lines')
    def validate_lines(cls, v):
        if len(v) > 100:
            raise ValueError('Too many order lines')
        return v
```

---

## Step 7: Monitoring & Alerting

### Grafana Dashboard JSON
Import this dashboard for instant visibility:

```json
{
  "dashboard": {
    "title": "ERP Agent Monitoring",
    "panels": [
      {
        "title": "Webhooks Received",
        "targets": [
          {
            "expr": "rate(webhooks_received_total[5m])"
          }
        ]
      },
      {
        "title": "Order Processing Time",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, order_processing_seconds_bucket)"
          }
        ]
      },
      {
        "title": "Fulfillment Status Breakdown",
        "targets": [
          {
            "expr": "fulfillment_status_total"
          }
        ]
      }
    ]
  }
}
```

### Alert Rules

```yaml
groups:
  - name: erp_agent_alerts
    interval: 30s
    rules:
      - alert: HighOrderProcessingTime
        expr: histogram_quantile(0.95, order_processing_seconds_bucket) > 5
        for: 5m
        annotations:
          summary: "Order processing is slow"
          
      - alert: HighErrorRate
        expr: rate(fulfillment_status_total{status="ERROR"}[5m]) > 0.1
        for: 5m
        annotations:
          summary: "High error rate detected"
```

---

## Step 8: Backup & Disaster Recovery

### Database Backups
```bash
# Automated PostgreSQL backups
pg_dump -h postgres -U agent erp_agent | gzip > backup_$(date +%Y%m%d).sql.gz

# Upload to S3
aws s3 cp backup_*.sql.gz s3://your-backup-bucket/
```

### Disaster Recovery Plan
1. **RTO (Recovery Time Objective)**: < 1 hour
2. **RPO (Recovery Point Objective)**: < 15 minutes
3. **Backup Strategy**: Hourly incremental, daily full
4. **Failover**: Multi-region deployment

---

## Step 9: Testing in Production

### Smoke Tests
```bash
# Test webhook endpoint
curl -X POST https://your-domain.com/webhooks/shopify \
  -H "X-Shopify-Topic: orders/paid" \
  -H "X-Shopify-Hmac-Sha256: YOUR_HMAC" \
  -d @test_order.json

# Verify Odoo connection
python -c "from odoo_integration import OdooClient; client = OdooClient(...); print('Connected:', client.authenticate())"
```

### Load Testing
```bash
# Use Apache Bench
ab -n 1000 -c 10 https://your-domain.com/health

# Use Locust
locust -f load_test.py --host=https://your-domain.com
```

---

## Step 10: Go-Live Checklist

- [ ] All environment variables configured
- [ ] Odoo connection tested
- [ ] Shopify webhooks configured and verified
- [ ] SSL certificates installed
- [ ] Monitoring dashboards created
- [ ] Alert rules configured
- [ ] Team trained on operations
- [ ] Runbook documented
- [ ] Backup procedures tested
- [ ] Rollback plan prepared
- [ ] Load testing completed
- [ ] Security audit passed

---

## Maintenance

### Regular Tasks
- **Daily**: Check monitoring dashboards
- **Weekly**: Review error logs
- **Monthly**: Security patches
- **Quarterly**: Disaster recovery drill

### Scaling
- **Horizontal**: Add more worker replicas
- **Vertical**: Increase container resources
- **Database**: Enable read replicas

---

## Troubleshooting

### Common Issues

**Issue**: Webhooks timing out
**Solution**: Increase worker count, optimize database queries

**Issue**: Odoo connection errors
**Solution**: Check network connectivity, verify credentials

**Issue**: High memory usage
**Solution**: Profile with `memory_profiler`, optimize data structures

---

## Support Contacts

- **On-Call Engineer**: oncall@company.com
- **DevOps Team**: devops@company.com
- **Odoo Admin**: odoo-admin@company.com

---

**Production Deployment Complete** ✅
