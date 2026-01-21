#!/bin/bash

# Business Data Scraper - VPS Deployment Script
# For Ubuntu/Debian servers

set -e

echo "=========================================="
echo "Business Data Scraper - VPS Deployment"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Please run as root or with sudo"
    exit 1
fi

# Variables
APP_DIR="/var/www/scraper"
SERVICE_USER="www-data"
REPO_URL="https://github.com/yourusername/Scrapper.git"

# Update system
echo "Updating system packages..."
apt-get update
apt-get upgrade -y

# Install dependencies
echo "Installing dependencies..."
apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    nginx \
    git \
    wget \
    gnupg \
    ca-certificates

# Create application directory
echo "Creating application directory..."
mkdir -p $APP_DIR
mkdir -p /var/log/scraper
chown -R $SERVICE_USER:$SERVICE_USER /var/log/scraper

# Clone repository (if not exists)
if [ ! -d "$APP_DIR/.git" ]; then
    echo "Cloning repository..."
    git clone $REPO_URL $APP_DIR
else
    echo "Updating repository..."
    cd $APP_DIR
    git pull
fi

cd $APP_DIR

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python packages
echo "Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium
playwright install-deps chromium

# Create output directory
mkdir -p output
chown -R $SERVICE_USER:$SERVICE_USER output

# Copy environment file
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "Please edit .env file with your configuration"
fi

# Setup systemd service
echo "Setting up systemd service..."
cp deployment/scraper.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable scraper
systemctl restart scraper

# Setup Nginx
echo "Setting up Nginx..."
cp deployment/nginx.conf /etc/nginx/sites-available/scraper
ln -sf /etc/nginx/sites-available/scraper /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
nginx -t

# Restart Nginx
systemctl restart nginx

# Setup firewall (if ufw is installed)
if command -v ufw &> /dev/null; then
    echo "Configuring firewall..."
    ufw allow 'Nginx Full'
    ufw allow OpenSSH
    ufw --force enable
fi

# Set permissions
chown -R $SERVICE_USER:$SERVICE_USER $APP_DIR

echo ""
echo "=========================================="
echo "Deployment completed!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit $APP_DIR/.env with your configuration"
echo "2. Edit $APP_DIR/config.json with your scraping queries"
echo "3. Update Nginx config with your domain: /etc/nginx/sites-available/scraper"
echo "4. Setup SSL with Let's Encrypt: certbot --nginx -d your-domain.com"
echo "5. Check service status: systemctl status scraper"
echo "6. View logs: journalctl -u scraper -f"
echo ""
echo "Your app should be running at: http://$(hostname -I | awk '{print $1}'):80"
echo ""
