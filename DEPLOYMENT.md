# Deployment Guide for Campus Resource Hub

This guide covers various deployment options for the Campus Resource Hub application.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Environment Setup](#environment-setup)
- [Deployment Options](#deployment-options)
  - [Option 1: VPS with Gunicorn + Nginx (Recommended)](#option-1-vps-with-gunicorn--nginx-recommended)
  - [Option 2: Docker Deployment](#option-2-docker-deployment)
  - [Option 3: Cloud Platform (Heroku)](#option-3-cloud-platform-heroku)
- [Post-Deployment](#post-deployment)
- [Monitoring & Maintenance](#monitoring--maintenance)

## Prerequisites

- Python 3.8 or higher
- MySQL Server 5.7 or higher
- Domain name (optional)
- SSL certificate (recommended for HTTPS)

## Environment Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd windsurf
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your production values
   ```

5. **Setup MySQL database**
   ```bash
   mysql -u root -p < database.sql
   ```

6. **Initialize admin password**
   ```bash
   # After starting the app, visit: http://your-domain/init_admin
   ```

## Deployment Options

### Option 1: VPS with Gunicorn + Nginx (Recommended)

#### Server Requirements
- Ubuntu 20.04+ or similar Linux distribution
- 2GB RAM minimum
- 20GB disk space minimum

#### Step 1: Install System Dependencies
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx mysql-server
```

#### Step 2: Setup MySQL
```bash
sudo mysql_secure_installation
mysql -u root -p < database.sql
```

#### Step 3: Deploy Application
```bash
# Create application directory
sudo mkdir -p /var/www/campus-resource-hub
sudo chown $USER:$USER /var/www/campus-resource-hub

# Copy files
cp -r . /var/www/campus-resource-hub/
cd /var/www/campus-resource-hub

# Create virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
nano .env  # Edit with production values
```

#### Step 4: Create Systemd Service
```bash
sudo nano /etc/systemd/system/campus-resource-hub.service
```

Add the following content:
```ini
[Unit]
Description=Campus Resource Hub Flask Application
After=network.target mysql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/campus-resource-hub
Environment="PATH=/var/www/campus-resource-hub/venv/bin"
ExecStart=/var/www/campus-resource-hub/venv/bin/gunicorn --workers 3 --bind unix:campus-resource-hub.sock -m 007 wsgi:app

[Install]
WantedBy=multi-user.target
```

Start the service:
```bash
sudo systemctl start campus-resource-hub
sudo systemctl enable campus-resource-hub
sudo systemctl status campus-resource-hub
```

#### Step 5: Configure Nginx
```bash
sudo nano /etc/nginx/sites-available/campus-resource-hub
```

Add the following content:
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location / {
        proxy_pass http://unix:/var/www/campus-resource-hub/campus-resource-hub.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/campus-resource-hub/static;
    }

    location /uploads {
        alias /var/www/campus-resource-hub/static/uploads;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/campus-resource-hub /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### Step 6: Setup SSL with Let's Encrypt
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

### Option 2: Docker Deployment

#### Create Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p static/uploads

EXPOSE 5000

CMD ["gunicorn", "--workers", "3", "--bind", "0.0.0.0:5000", "wsgi:app"]
```

#### Create docker-compose.yml
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - MYSQL_HOST=mysql
      - MYSQL_USER=root
      - MYSQL_PASSWORD=yourpassword
      - MYSQL_DB=campus_resource_hub
    depends_on:
      - mysql
    volumes:
      - ./static/uploads:/app/static/uploads

  mysql:
    image: mysql:8.0
    environment:
      - MYSQL_ROOT_PASSWORD=yourpassword
      - MYSQL_DATABASE=campus_resource_hub
    volumes:
      - mysql_data:/var/lib/mysql
      - ./database.sql:/docker-entrypoint-initdb.d/database.sql

volumes:
  mysql_data:
```

#### Deploy with Docker
```bash
docker-compose up -d
```

### Option 3: Cloud Platform (Heroku)

#### Prerequisites
- Heroku CLI installed
- Heroku account

#### Deploy Steps
```bash
# Login to Heroku
heroku login

# Create app
heroku create campus-resource-hub

# Add MySQL addon
heroku addons:create cleardb:ignite

# Set environment variables
heroku config:set SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(16))')
heroku config:set MYSQL_HOST=$(heroku config:get CLEARDB_DATABASE_URL | cut -d'@' -f2 | cut -d'/' -f1)
heroku config:set MYSQL_USER=$(heroku config:get CLEARDB_DATABASE_URL | cut -d':' -f2 | cut -d'@' -f1)
heroku config:set MYSQL_PASSWORD=$(heroku config:get CLEARDB_DATABASE_URL | cut -d':' -f3 | cut -d'@' -f1)
heroku config:set MYSQL_DB=$(heroku config:get CLEARDB_DATABASE_URL | cut -d'/' -f4)

# Deploy
git push heroku main

# Initialize database
heroku run python init_db.py
heroku run python -c "from app import app; from wsgi import app; print('Visit /init_admin to set admin password')"
```

## Post-Deployment

1. **Initialize Admin Password**
   - Visit `http://your-domain/init_admin`
   - Default password: `admin123`
   - Change immediately after first login

2. **Test All Features**
   - Home page loads correctly
   - Notes, Syllabus, Notices pages work
   - Admin login works
   - File uploads work
   - All CRUD operations work

3. **Setup Backups**
   ```bash
   # Database backup
   mysqldump -u root -p campus_resource_hub > backup_$(date +%Y%m%d).sql
   
   # File backup
   tar -czf uploads_backup_$(date +%Y%m%d).tar.gz static/uploads/
   ```

4. **Setup Monitoring**
   - Monitor server resources (CPU, RAM, Disk)
   - Monitor application logs
   - Setup error tracking (Sentry, etc.)
   - Setup uptime monitoring

## Monitoring & Maintenance

### Log Monitoring
```bash
# Application logs
sudo journalctl -u campus-resource-hub -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Regular Maintenance
- Update dependencies regularly
- Monitor disk space for uploads
- Clean old logs periodically
- Update SSL certificates (auto-renew with Let's Encrypt)
- Database optimization and backups

### Security Best Practices
- Keep system updated
- Use strong passwords
- Enable firewall
- Regular security audits
- Monitor for suspicious activity
- Keep backups secure

## Troubleshooting

### Application won't start
```bash
# Check service status
sudo systemctl status campus-resource-hub

# Check logs
sudo journalctl -u campus-resource-hub -n 50

# Restart service
sudo systemctl restart campus-resource-hub
```

### Database connection issues
```bash
# Check MySQL status
sudo systemctl status mysql

# Test connection
mysql -u root -p -h localhost campus_resource_hub
```

### File upload issues
```bash
# Check permissions
ls -la static/uploads/
sudo chown -R www-data:www-data static/uploads/
sudo chmod -R 755 static/uploads/
```

## Support

For issues or questions:
- Check application logs
- Review this deployment guide
- Check Flask documentation
- Check MySQL documentation
