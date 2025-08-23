#!/usr/bin/env python3
"""
Production Startup Script for AI Camera Detection System
Enhanced with security, monitoring, and educational institution features
"""

import uvicorn
import os
import sys
import logging
import ssl
import subprocess
import time
from pathlib import Path
from datetime import datetime

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import production config
try:
    from config.production import *
except ImportError:
    print("❌ Production config not found. Please create config/production.py")
    sys.exit(1)

# Configure production logging
def setup_production_logging():
    """Setup production-grade logging with rotation and formatting"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=LOG_FORMAT,
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Create logger
    logger = logging.getLogger("examguard_production")
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    return logger

def validate_production_environment():
    """Validate production environment requirements"""
    logger = logging.getLogger("examguard_production")
    
    logger.info("🔍 Validating production environment...")
    
    # Check critical files
    critical_files = [
        "models/best500.pt",
        "templates/dashboard.html",
        "src/main.py",
        "src/dashboard.py"
    ]
    
    for file_path in critical_files:
        if not os.path.exists(file_path):
            logger.error(f"❌ Critical file missing: {file_path}")
            return False
    
    # Check SSL certificates if HTTPS is enabled
    if USE_HTTPS:
        if not SSL_CERT_PATH or not SSL_KEY_PATH:
            logger.warning("⚠️  HTTPS enabled but SSL certificates not configured")
        elif not os.path.exists(SSL_CERT_PATH) or not os.path.exists(SSL_KEY_PATH):
            logger.error("❌ SSL certificate files not found")
            return False
    
    # Check database directory
    db_dir = Path(".").parent
    if not db_dir.exists():
        logger.error("❌ Database directory not accessible")
        return False
    
    # Check backup directory
    backup_dir = Path(BACKUP_PATH)
    backup_dir.mkdir(exist_ok=True)
    
    logger.info("✅ Production environment validation completed")
    return True

def setup_ssl_context():
    """Setup SSL context for HTTPS"""
    if not USE_HTTPS:
        return None
    
    try:
        ssl_context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        ssl_context.load_cert_chain(SSL_CERT_PATH, SSL_KEY_PATH)
        return ssl_context
    except Exception as e:
        logging.error(f"❌ Failed to setup SSL context: {e}")
        return None

def create_systemd_service():
    """Create systemd service file for production deployment"""
    service_content = f"""[Unit]
Description=ExamGuard AI Camera Detection System
After=network.target

[Service]
Type=exec
User=examguard
Group=examguard
WorkingDirectory={os.getcwd()}
Environment=PATH={os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin')}
Environment=PYTHONPATH={os.getcwd()}
ExecStart={sys.executable} {os.path.join(os.getcwd(), 'run_production.py')}
Restart=always
RestartSec=10

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths={os.getcwd()}/logs {os.getcwd()}/backups

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
"""
    
    service_file = "/etc/systemd/system/examguard.service"
    try:
        with open("examguard.service", "w") as f:
            f.write(service_content)
        print(f"✅ Systemd service file created: examguard.service")
        print(f"📝 To install: sudo cp examguard.service {service_file}")
        print(f"📝 Then run: sudo systemctl enable examguard")
    except Exception as e:
        print(f"❌ Failed to create systemd service: {e}")

def setup_monitoring():
    """Setup production monitoring"""
    logger = logging.getLogger("examguard_production")
    
    # Create monitoring directory
    monitoring_dir = Path("monitoring")
    monitoring_dir.mkdir(exist_ok=True)
    
    # Create health check script
    health_check_script = """#!/bin/bash
# Health check script for ExamGuard AI
curl -f http://localhost:8000/health > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "OK"
    exit 0
else
    echo "FAILED"
    exit 1
fi
"""
    
    try:
        with open("monitoring/health_check.sh", "w") as f:
            f.write(health_check_script)
        os.chmod("monitoring/health_check.sh", 0o755)
        logger.info("✅ Health check script created")
    except Exception as e:
        logger.error(f"❌ Failed to create health check script: {e}")

def main():
    """Main production startup function"""
    print("🚀 Starting ExamGuard AI - Production Deployment")
    print("🎓 Educational Institution Edition")
    print("📍 Environment: Production")
    print("🌐 Server: https://0.0.0.0:8000" if USE_HTTPS else "🌐 Server: http://0.0.0.0:8000")
    print("📊 Dashboard: https://0.0.0.0:8000/dashboard/" if USE_HTTPS else "📊 Dashboard: http://0.0.0.0:8000/dashboard/")
    print("📚 API Docs: https://0.0.0.0:8000/docs" if USE_HTTPS else "📚 API Docs: http://0.0.0.0:8000/docs")
    print("🏥 Health Check: https://0.0.0.0:8000/health" if USE_HTTPS else "🏥 Health Check: http://0.0.0.0:8000/health")
    print("-" * 60)
    
    # Setup logging
    logger = setup_production_logging()
    
    # Validate environment
    if not validate_production_environment():
        logger.error("❌ Production environment validation failed")
        sys.exit(1)
    
    # Setup monitoring
    setup_monitoring()
    
    # Create systemd service file
    create_systemd_service()
    
    # Setup SSL context
    ssl_context = setup_ssl_context() if USE_HTTPS else None
    
    try:
        # Start the production server
        uvicorn.run(
            "src.main:app",
            host=HOST,
            port=PORT,
            reload=False,  # Disable reload in production
            log_level=LOG_LEVEL.lower(),
            access_log=True,
            workers=WORKERS,
            ssl_certfile=SSL_CERT_PATH if USE_HTTPS and SSL_CERT_PATH else None,
            ssl_keyfile=SSL_KEY_PATH if USE_HTTPS and SSL_KEY_PATH else None,
            proxy_headers=True,
            forwarded_allow_ips="*"
        )
    except KeyboardInterrupt:
        logger.info("🛑 Production server stopped by user")
    except Exception as e:
        logger.error(f"❌ Production server startup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 