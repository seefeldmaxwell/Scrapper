# Deployment Guide

This guide covers multiple deployment options for the Business Data Scraper web application.

## Table of Contents

1. [Docker Deployment](#docker-deployment)
2. [VPS Deployment](#vps-deployment)
3. [Cloud Platform Deployment](#cloud-platform-deployment)
4. [Production Considerations](#production-considerations)

---

## Docker Deployment

The easiest way to deploy the scraper is using Docker.

### Prerequisites

- Docker installed
- Docker Compose installed

### Quick Start

1. Clone the repository:
```bash
git clone <your-repo-url>
cd Scrapper
```

2. Build and run with Docker Compose:
```bash
docker-compose up -d
```

3. Access the application:
```
http://localhost:5000
```

### Docker Commands

```bash
# Build the image
docker build -t business-scraper .

# Run the container
docker run -d -p 5000:5000 \
  -v $(pwd)/output:/app/output \
  -v $(pwd)/config.json:/app/config.json \
  --name scraper \
  business-scraper

# View logs
docker logs -f scraper

# Stop the container
docker stop scraper

# Remove the container
docker rm scraper
```

### Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

---

## VPS Deployment

Deploy on any VPS (Ubuntu/Debian) with systemd and Nginx.

### Prerequisites

- Ubuntu 20.04+ or Debian 10+
- Root or sudo access
- Domain name (optional, for HTTPS)

### Automated Deployment

Run the automated deployment script:

```bash
# Download and run the deployment script
sudo bash deployment/deploy_vps.sh
```

### Manual Deployment

#### 1. Install Dependencies

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-venv nginx git
```

#### 2. Clone Repository

```bash
sudo mkdir -p /var/www/scraper
cd /var/www/scraper
sudo git clone <your-repo-url> .
```

#### 3. Setup Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

#### 4. Configure Environment

```bash
cp .env.example .env
nano .env  # Edit with your settings
```

#### 5. Setup Systemd Service

```bash
sudo cp deployment/scraper.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable scraper
sudo systemctl start scraper
```

#### 6. Configure Nginx

```bash
sudo cp deployment/nginx.conf /etc/nginx/sites-available/scraper
sudo ln -s /etc/nginx/sites-available/scraper /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 7. Setup SSL (Optional but Recommended)

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is setup automatically
```

### Service Management

```bash
# Check status
sudo systemctl status scraper

# View logs
sudo journalctl -u scraper -f

# Restart service
sudo systemctl restart scraper

# Stop service
sudo systemctl stop scraper
```

---

## Cloud Platform Deployment

### DigitalOcean

#### Option 1: Docker on Droplet

1. Create a Droplet (Ubuntu 22.04, Docker pre-installed)
2. SSH into your droplet
3. Clone repository and run:
```bash
git clone <your-repo-url>
cd Scrapper
docker-compose up -d
```

#### Option 2: App Platform

Create `app.yaml`:
```yaml
name: business-scraper
services:
  - name: web
    github:
      repo: yourusername/Scrapper
      branch: main
    build_command: pip install -r requirements.txt && playwright install chromium
    run_command: python app_production.py
    envs:
      - key: FLASK_ENV
        value: production
    http_port: 5000
    instance_count: 1
    instance_size_slug: basic-s
```

Deploy via:
1. DigitalOcean Dashboard → App Platform → Create App
2. Connect your GitHub repository
3. Use the `app.yaml` configuration

### AWS (Elastic Beanstalk)

1. Install EB CLI:
```bash
pip install awsebcli
```

2. Initialize EB:
```bash
eb init -p python-3.11 business-scraper
```

3. Create `.ebextensions/python.config`:
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app_production:app
  aws:elasticbeanstalk:application:environment:
    FLASK_ENV: production
```

4. Deploy:
```bash
eb create business-scraper-env
eb open
```

### Railway

1. Install Railway CLI:
```bash
npm install -g @railway/cli
```

2. Login and deploy:
```bash
railway login
railway init
railway up
```

3. Add `railway.json`:
```json
{
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "python app_production.py",
    "restartPolicyType": "ON_FAILURE"
  }
}
```

### Render

Create `render.yaml`:
```yaml
services:
  - type: web
    name: business-scraper
    env: python
    buildCommand: "pip install -r requirements.txt && playwright install chromium"
    startCommand: "python app_production.py"
    envVars:
      - key: FLASK_ENV
        value: production
    plan: starter
```

Deploy via:
1. Connect GitHub repository to Render
2. Use the `render.yaml` blueprint

### Heroku

1. Install Heroku CLI
2. Create `Procfile`:
```
web: python app_production.py
```

3. Create `runtime.txt`:
```
python-3.11.0
```

4. Deploy:
```bash
heroku create business-scraper
heroku buildpacks:add heroku/python
heroku buildpacks:add https://github.com/heroku/heroku-buildpack-playwright
git push heroku main
```

### Google Cloud Run

1. Build container:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/business-scraper
```

2. Deploy:
```bash
gcloud run deploy business-scraper \
  --image gcr.io/PROJECT_ID/business-scraper \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 5000
```

---

## Production Considerations

### Environment Variables

Always set these in production:

```bash
FLASK_ENV=production
SECRET_KEY=<random-strong-key>
HOST=0.0.0.0
PORT=5000
```

### Security

1. **Use HTTPS**: Always use SSL/TLS in production
2. **Set SECRET_KEY**: Generate a strong random key
3. **Firewall**: Restrict access to necessary ports only
4. **Update regularly**: Keep dependencies up to date
5. **Monitor logs**: Setup log monitoring and alerts

### Performance

1. **Use a reverse proxy**: Nginx or Apache
2. **Enable caching**: For static files
3. **Use Gunicorn**: For production WSGI server
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app_production:app
   ```
4. **Setup CDN**: For static assets
5. **Database**: Consider adding PostgreSQL for task queue

### Monitoring

1. **Application Logs**:
   ```bash
   tail -f /var/log/scraper/access.log
   tail -f /var/log/scraper/error.log
   ```

2. **System Resources**:
   ```bash
   htop
   df -h
   free -m
   ```

3. **Service Status**:
   ```bash
   systemctl status scraper
   systemctl status nginx
   ```

### Backup

Regular backups of:
- Configuration files (`config.json`, `.env`)
- Output data (`output/` directory)
- Database (if using one)

```bash
# Backup script
tar -czf backup-$(date +%Y%m%d).tar.gz config.json output/
```

### Scaling

For high-volume scraping:

1. **Horizontal Scaling**: Deploy multiple instances behind a load balancer
2. **Queue System**: Use Celery + Redis for task queue
3. **Database**: PostgreSQL for results storage
4. **Cache**: Redis for session and rate limiting
5. **CDN**: CloudFlare or AWS CloudFront

### Cost Optimization

**Estimated Monthly Costs:**

| Platform | Plan | Cost | Notes |
|----------|------|------|-------|
| DigitalOcean Droplet | Basic | $6/mo | 1GB RAM |
| Railway | Starter | $5/mo | 512MB RAM |
| Render | Free | $0/mo | Sleeps after inactivity |
| Heroku | Free/Hobby | $0-7/mo | Limited hours |
| AWS Lightsail | Nano | $3.50/mo | 512MB RAM |
| VPS (Vultr/Linode) | Basic | $5/mo | 1GB RAM |

**Recommendation**: Start with DigitalOcean Droplet ($6/mo) or Railway ($5/mo) for best value and performance.

---

## Troubleshooting

### Common Issues

**Port already in use:**
```bash
sudo lsof -i :5000
sudo kill -9 <PID>
```

**Playwright installation fails:**
```bash
playwright install-deps
playwright install chromium
```

**Permission denied:**
```bash
sudo chown -R $USER:$USER /var/www/scraper
```

**Service won't start:**
```bash
journalctl -u scraper -n 50
```

**Nginx configuration error:**
```bash
sudo nginx -t
sudo tail -f /var/log/nginx/error.log
```

---

## Support

For issues or questions:
- Check logs: `journalctl -u scraper -f`
- Review configuration: `config.json`, `.env`
- Test locally first with `python app.py`
- Check firewall settings
- Verify DNS settings (if using domain)

## Updates

To update the application:

```bash
cd /var/www/scraper
git pull
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart scraper
```
