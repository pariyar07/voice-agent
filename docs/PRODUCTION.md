# Production Deployment Guide

This guide covers deploying the AI Therapist to production environments.

## Pre-Deployment Checklist

- [ ] All API keys configured
- [ ] HTTPS/TLS certificates obtained
- [ ] Domain name configured
- [ ] Monitoring and alerting set up
- [ ] Backup strategy defined
- [ ] Crisis response workflow tested
- [ ] Load testing completed
- [ ] Security audit performed

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Load Balancer                         │
│                    (HTTPS Termination)                       │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
┌─────────────────────────┐     ┌─────────────────────────┐
│     Twilio Service      │     │     Twilio Service      │
│      (Instance 1)       │     │      (Instance 2)       │
└─────────────────────────┘     └─────────────────────────┘
              │                               │
              └───────────────┬───────────────┘
                              ▼
                    ┌─────────────────┐
                    │      Redis      │
                    │  (Session State)│
                    └─────────────────┘
```

## Deployment Options

### Option 1: Docker Compose (Single Server)

Best for: Small deployments, testing, <100 concurrent users

```bash
# Production docker-compose
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  twilio-server:
    restart: always
    environment:
      - LOG_LEVEL=WARNING
      - PYTHONUNBUFFERED=1
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s

  nginx:
    image: nginx:alpine
    ports:
      - '80:80'
      - '443:443'
    volumes:
      - ./docker/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/nginx/ssl:ro
      - ./certbot/www:/var/www/certbot:ro
    depends_on:
      - twilio-server
    networks:
      - therapist-net
    restart: always

  redis:
    restart: always
    volumes:
      - redis-data:/data
    command: redis-server --appendonly yes --maxmemory 256mb --maxmemory-policy allkeys-lru
```

### Option 2: Kubernetes

Best for: Larger deployments, auto-scaling, >100 concurrent users

See the `k8s/` directory for Kubernetes manifests (if provided) or adapt the following:

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-therapist-twilio
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-therapist-twilio
  template:
    metadata:
      labels:
        app: ai-therapist-twilio
    spec:
      containers:
      - name: twilio-server
        image: your-registry/ai-therapist:latest
        ports:
        - containerPort: 8000
        env:
        - name: LOG_LEVEL
          value: "WARNING"
        envFrom:
        - secretRef:
            name: ai-therapist-secrets
        resources:
          limits:
            cpu: "1"
            memory: "1Gi"
          requests:
            cpu: "500m"
            memory: "512Mi"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 10
```

### Option 3: Cloud Platform

**AWS**
- Use ECS or EKS for container orchestration
- ALB for load balancing with WebSocket support
- ElastiCache for Redis
- ACM for SSL certificates

**Google Cloud**
- Cloud Run for serverless containers
- Cloud Load Balancer
- Memorystore for Redis
- Cloud Armor for security

**Azure**
- Azure Container Apps or AKS
- Azure Front Door
- Azure Cache for Redis
- Azure Key Vault for secrets

## HTTPS/TLS Setup

### Using Let's Encrypt (Recommended)

```bash
# Install certbot
apt-get install certbot python3-certbot-nginx

# Get certificate
certbot certonly --webroot -w /var/www/certbot \
  -d your-domain.com \
  --email your-email@example.com \
  --agree-tos

# Certificate renewal (add to crontab)
0 0 1 * * certbot renew --quiet
```

### Certificate Files

Place certificates in `certs/` directory:
- `fullchain.pem` - Full certificate chain
- `privkey.pem` - Private key

Update `docker/nginx.conf`:
```nginx
ssl_certificate /etc/nginx/ssl/fullchain.pem;
ssl_certificate_key /etc/nginx/ssl/privkey.pem;
```

## Environment Configuration

### Production Environment Variables

```bash
# .env.production

# Logging
LOG_LEVEL=WARNING

# Security
TWILIO_VALIDATE_SIGNATURE=true

# Performance
UVICORN_WORKERS=4
UVICORN_TIMEOUT=120

# Redis
REDIS_URL=redis://redis:6379/0

# Feature flags
ENABLE_MEMORY=false
ENABLE_ANALYTICS=false
ENABLE_COMPLIANCE_LOGGING=false
```

### Secrets Management

**Never commit secrets to git.** Use:

1. **Environment variables** (basic)
2. **Docker secrets** (Docker Swarm)
3. **Kubernetes secrets** (K8s)
4. **HashiCorp Vault** (enterprise)
5. **Cloud provider secrets** (AWS Secrets Manager, GCP Secret Manager)

## Monitoring & Observability

### Health Checks

The `/health` endpoint returns:
```json
{"status": "healthy", "service": "ai-therapist-twilio"}
```

### Metrics to Monitor

| Metric | Warning Threshold | Critical Threshold |
|--------|-------------------|-------------------|
| Response latency | >2s | >5s |
| Error rate | >1% | >5% |
| Active sessions | >80% capacity | >95% capacity |
| Memory usage | >70% | >90% |
| CPU usage | >70% | >90% |

### Logging

Configure structured logging for production:

```bash
# .env
LOG_LEVEL=WARNING
LOG_FORMAT=json
```

Logs will be JSON formatted for easy parsing by log aggregators (ELK, Datadog, etc.).

### Alerting

Set up alerts for:
- Service health check failures
- Error rate spikes
- Crisis keyword detections (for review)
- Session duration anomalies
- API rate limit approaching

## Scaling Considerations

### Horizontal Scaling

The service is stateless and can scale horizontally:

```bash
# Scale to 3 instances
docker-compose up --scale twilio-server=3 -d
```

### Session Affinity

WebSocket connections require session affinity (sticky sessions). Configure your load balancer:

**Nginx:**
```nginx
upstream twilio_backend {
    ip_hash;  # Sticky sessions
    server twilio-server-1:8000;
    server twilio-server-2:8000;
}
```

**AWS ALB:**
- Enable stickiness on target group
- Set stickiness duration to 30 minutes (session length)

### Resource Requirements

| Concurrent Users | CPU | Memory | Instances |
|------------------|-----|--------|-----------|
| 1-10 | 1 core | 1 GB | 1 |
| 10-50 | 2 cores | 2 GB | 2 |
| 50-100 | 4 cores | 4 GB | 3-4 |
| 100+ | Scale horizontally | | 5+ |

## Security Hardening

### 1. Enable Twilio Signature Validation

```python
# Uncomment in production
TWILIO_VALIDATE_SIGNATURE=true
```

### 2. Rate Limiting

Already configured in nginx.conf:
```nginx
limit_req_zone $binary_remote_addr zone=twilio_limit:10m rate=10r/s;
```

### 3. Network Security

- Use private subnets for backend services
- Restrict Redis access to internal network
- Use security groups/firewalls
- Enable DDoS protection (Cloudflare, AWS Shield)

### 4. Secrets Rotation

- Rotate API keys quarterly
- Rotate Twilio auth token monthly
- Automate rotation where possible

### 5. Audit Logging

Enable compliance logging in V2:
```bash
ENABLE_COMPLIANCE_LOGGING=true
```

## Backup & Recovery

### What to Backup

| Component | Backup Frequency | Retention |
|-----------|------------------|-----------|
| Configuration | On change | 30 days |
| Redis data | Daily | 7 days |
| Logs | Real-time | 90 days |
| Certificates | On renewal | 1 year |

### Disaster Recovery

1. **RPO (Recovery Point Objective)**: 1 hour
2. **RTO (Recovery Time Objective)**: 15 minutes

**Recovery steps:**
1. Deploy from container registry
2. Restore configuration from backup
3. Update DNS/load balancer
4. Verify health checks
5. Resume traffic

## Cost Optimization

### API Costs

| Service | Usage | Monthly Cost |
|---------|-------|--------------|
| Azure OpenAI | 1M tokens | ~$30 |
| ElevenLabs | 100K chars | ~$22 |
| Deepgram | 100 hours | ~$7 |
| Twilio | 1000 min | ~$10 |

### Optimization Tips

1. **Cache common responses** (greetings, crisis responses)
2. **Use streaming** for faster perceived response
3. **Implement conversation summarization** to reduce token usage
4. **Set session limits** to prevent runaway costs
5. **Monitor and alert** on unusual usage patterns

## Maintenance

### Scheduled Maintenance

- **Daily**: Review error logs
- **Weekly**: Check API usage and costs
- **Monthly**: Rotate secrets, update dependencies
- **Quarterly**: Security audit, load testing

### Updates

```bash
# Pull latest changes
git pull origin main

# Rebuild and deploy
docker-compose build --no-cache
docker-compose up -d

# Verify health
curl https://your-domain/health
```

### Rollback

```bash
# Quick rollback to previous version
docker-compose down
docker tag ai-therapist:latest ai-therapist:failed
docker tag ai-therapist:previous ai-therapist:latest
docker-compose up -d
```

## Next Steps

- [Configuration Reference](CONFIGURATION.md)
- [Architecture Overview](ARCHITECTURE.md)
- [Troubleshooting Guide](GETTING_STARTED.md#troubleshooting)
