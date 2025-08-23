#!/usr/bin/env python3
"""
One-Click Setup Script for Colleges
Automates the entire setup process for educational institutions
"""

import os
import sys
import subprocess
import json
import requests
from pathlib import Path
import getpass
import platform

def print_banner():
    """Print setup banner"""
    print("=" * 70)
    print("🎓 AI Camera Detection - College Setup Wizard")
    print("=" * 70)
    print("This wizard will help you set up the AI Camera Detection")
    print("platform for your educational institution.")
    print("=" * 70)

def get_college_info():
    """Get college information"""
    print("\n📚 College Information")
    print("-" * 30)
    
    college_name = input("Enter your college/university name: ").strip()
    contact_email = input("Enter contact email: ").strip()
    lms_type = input("What LMS do you use? (canvas/blackboard/moodle/none): ").strip().lower()
    
    return {
        "college_name": college_name,
        "contact_email": contact_email,
        "lms_type": lms_type
    }

def get_lms_config(lms_type):
    """Get LMS configuration"""
    if lms_type == "none":
        return None
    
    print(f"\n🔗 {lms_type.title()} LMS Configuration")
    print("-" * 40)
    
    base_url = input(f"Enter your {lms_type} base URL (e.g., https://yourcollege.{lms_type}.com): ").strip()
    api_key = getpass.getpass(f"Enter your {lms_type} API key: ").strip()
    
    return {
        "base_url": base_url,
        "api_key": api_key
    }

def check_system_requirements():
    """Check if system meets requirements"""
    print("\n🔍 Checking System Requirements")
    print("-" * 35)
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Check available disk space
    try:
        import shutil
        total, used, free = shutil.disk_usage(".")
        free_gb = free // (1024**3)
        if free_gb < 5:
            print(f"❌ Insufficient disk space. Need at least 5GB, have {free_gb}GB")
            return False
        print(f"✅ Disk space: {free_gb}GB available")
    except:
        print("⚠️  Could not check disk space")
    
    # Check internet connection
    try:
        requests.get("https://www.google.com", timeout=5)
        print("✅ Internet connection available")
    except:
        print("❌ No internet connection")
        return False
    
    return True

def install_dependencies():
    """Install system dependencies"""
    print("\n📦 Installing Dependencies")
    print("-" * 30)
    
    system = platform.system().lower()
    
    if system == "linux":
        # Install system packages
        packages = [
            "python3-venv",
            "python3-pip",
            "build-essential",
            "libssl-dev",
            "libffi-dev",
            "python3-dev"
        ]
        
        for package in packages:
            print(f"Installing {package}...")
            result = subprocess.run(["sudo", "apt-get", "install", "-y", package], 
                                  capture_output=True, text=True)
            if result.returncode != 0:
                print(f"⚠️  Could not install {package}")
    
    elif system == "darwin":  # macOS
        # Check if Homebrew is installed
        result = subprocess.run(["which", "brew"], capture_output=True)
        if result.returncode != 0:
            print("Installing Homebrew...")
            install_script = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
            subprocess.run(install_script, shell=True)
        
        # Install packages
        packages = ["python3", "openssl", "pkg-config"]
        for package in packages:
            print(f"Installing {package}...")
            subprocess.run(["brew", "install", package], capture_output=True)
    
    elif system == "windows":
        print("Please ensure you have Python 3.8+ installed from python.org")
        print("The script will handle the rest automatically.")
    
    return True

def setup_virtual_environment():
    """Set up Python virtual environment"""
    print("\n🐍 Setting up Python Environment")
    print("-" * 35)
    
    if os.path.exists("venv"):
        print("✅ Virtual environment already exists")
        return True
    
    result = subprocess.run(["python", "-m", "venv", "venv"], capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ Failed to create virtual environment")
        return False
    
    print("✅ Virtual environment created")
    return True

def install_python_packages():
    """Install Python packages"""
    print("\n📚 Installing Python Packages")
    print("-" * 35)
    
    # Determine pip command
    if platform.system().lower() == "windows":
        pip_cmd = "venv\\Scripts\\pip"
    else:
        pip_cmd = "venv/bin/pip"
    
    # Upgrade pip
    subprocess.run([pip_cmd, "install", "--upgrade", "pip"], capture_output=True)
    
    # Install requirements
    result = subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], 
                          capture_output=True, text=True)
    
    if result.returncode != 0:
        print("❌ Failed to install Python packages")
        print(result.stderr)
        return False
    
    print("✅ Python packages installed")
    return True

def initialize_database():
    """Initialize the database"""
    print("\n🗄️  Setting up Database")
    print("-" * 25)
    
    # Determine python command
    if platform.system().lower() == "windows":
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    result = subprocess.run([python_cmd, "scripts/init_database.py"], 
                          capture_output=True, text=True)
    
    if result.returncode != 0:
        print("❌ Failed to initialize database")
        print(result.stderr)
        return False
    
    print("✅ Database initialized")
    return True

def create_config_file(college_info, lms_config):
    """Create configuration file"""
    print("\n⚙️  Creating Configuration")
    print("-" * 30)
    
    config = {
        "college_name": college_info["college_name"],
        "contact_email": college_info["contact_email"],
        "lms_type": college_info["lms_type"],
        "lms_config": lms_config,
        "setup_date": str(Path().absolute()),
        "version": "1.0.0"
    }
    
    # Save college config
    with open("college_config.json", "w") as f:
        json.dump(config, f, indent=2)
    
    # Create .env file
    env_content = f"""# AI Camera Detection Configuration
# Generated by setup wizard

# College Information
COLLEGE_NAME={college_info['college_name']}
CONTACT_EMAIL={college_info['contact_email']}

# Database
DATABASE_URL=sqlite:///./ai_detection.db

# Security
SECRET_KEY={os.urandom(32).hex()}

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=False

# AI Models
DEFAULT_MODEL_PATH=models/pretrained/yolov8n.pt

# Detection Settings
DEFAULT_CONFIDENCE_THRESHOLD=0.6
DETECTION_INTERVAL=0.1
MAX_CAMERAS=10

# Behavioral Analysis
ENABLE_BEHAVIORAL_ANALYSIS=True
BEHAVIORAL_SCORE_WEIGHT=0.3

# Alert Settings
ALERT_THRESHOLD=0.7
ENABLE_EMAIL_ALERTS=False

# LMS Integration
ENABLE_LMS_INTEGRATION=True
LMS_SYNC_INTERVAL=300
"""
    
    if lms_config:
        if college_info["lms_type"] == "canvas":
            env_content += f"""
# Canvas LMS
CANVAS_API_KEY={lms_config['api_key']}
CANVAS_BASE_URL={lms_config['base_url']}
"""
        elif college_info["lms_type"] == "blackboard":
            env_content += f"""
# Blackboard LMS
BLACKBOARD_API_KEY={lms_config['api_key']}
BLACKBOARD_BASE_URL={lms_config['base_url']}
"""
        elif college_info["lms_type"] == "moodle":
            env_content += f"""
# Moodle LMS
MOODLE_API_KEY={lms_config['api_key']}
MOODLE_BASE_URL={lms_config['base_url']}
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    print("✅ Configuration files created")
    return True

def download_models():
    """Download AI models"""
    print("\n🤖 Downloading AI Models")
    print("-" * 30)
    
    models_dir = Path("models/pretrained")
    models_dir.mkdir(parents=True, exist_ok=True)
    
    # Check if YOLO model exists
    yolo_path = models_dir / "yolov8n.pt"
    if yolo_path.exists():
        print("✅ YOLO model already exists")
        return True
    
    print("Downloading YOLOv8n model...")
    print("This may take a few minutes...")
    
    # Use ultralytics to download model
    try:
        from ultralytics import YOLO
        model = YOLO("yolov8n.pt")
        print("✅ YOLO model downloaded")
        return True
    except Exception as e:
        print(f"❌ Failed to download model: {e}")
        return False

def create_startup_scripts():
    """Create startup scripts"""
    print("\n🚀 Creating Startup Scripts")
    print("-" * 30)
    
    # Create startup script
    if platform.system().lower() == "windows":
        startup_script = """@echo off
echo Starting AI Camera Detection Platform...
call venv\\Scripts\\activate
python run.py
pause
"""
        with open("start_platform.bat", "w") as f:
            f.write(startup_script)
    else:
        startup_script = """#!/bin/bash
echo "Starting AI Camera Detection Platform..."
source venv/bin/activate
python run.py
"""
        with open("start_platform.sh", "w") as f:
            f.write(startup_script)
        os.chmod("start_platform.sh", 0o755)
    
    print("✅ Startup scripts created")
    return True

def create_documentation(college_info):
    """Create college-specific documentation"""
    print("\n📚 Creating Documentation")
    print("-" * 30)
    
    docs_dir = Path("docs/college")
    docs_dir.mkdir(parents=True, exist_ok=True)
    
    # Create setup guide
    setup_guide = f"""# {college_info['college_name']} - AI Camera Detection Setup Guide

## Quick Start

1. **Start the Platform:**
   ```bash
   # Windows
   start_platform.bat
   
   # Mac/Linux
   ./start_platform.sh
   ```

2. **Access the Dashboard:**
   - URL: http://localhost:8000/dashboard/
   - Default admin credentials: admin/admin123

3. **Configure Cameras:**
   - Go to Camera Management
   - Add your exam room cameras
   - Set detection parameters

4. **LMS Integration:**
   - Configure your {college_info['lms_type']} integration
   - Sync exam schedules
   - Set up violation alerts

## Support

For technical support, contact: {college_info['contact_email']}

## Configuration

- Configuration file: `college_config.json`
- Environment variables: `.env`
- Database: `ai_detection.db`

## Security Notes

- Change default admin password immediately
- Configure SSL for production use
- Set up proper firewall rules
- Regular backups recommended
"""
    
    with open(docs_dir / "setup_guide.md", "w") as f:
        f.write(setup_guide)
    
    print("✅ Documentation created")
    return True

def run_initial_test():
    """Run initial system test"""
    print("\n🧪 Running System Test")
    print("-" * 25)
    
    # Determine python command
    if platform.system().lower() == "windows":
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    # Test basic functionality
    try:
        result = subprocess.run([python_cmd, "-c", "import src.main; print('✅ Import successful')"], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✅ System test passed")
            return True
        else:
            print("❌ System test failed")
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print("❌ System test timed out")
        return False

def print_success_message(college_info):
    """Print success message"""
    print("\n" + "=" * 70)
    print("🎉 Setup Complete!")
    print("=" * 70)
    print(f"Congratulations! The AI Camera Detection platform has been")
    print(f"successfully set up for {college_info['college_name']}.")
    print()
    print("📋 Next Steps:")
    print("1. Start the platform:")
    if platform.system().lower() == "windows":
        print("   start_platform.bat")
    else:
        print("   ./start_platform.sh")
    print()
    print("2. Access the dashboard:")
    print("   http://localhost:8000/dashboard/")
    print()
    print("3. Default login credentials:")
    print("   Username: admin")
    print("   Password: admin123")
    print("   ⚠️  Change this password immediately!")
    print()
    print("4. Configure your cameras and LMS integration")
    print()
    print("📚 Documentation:")
    print("   docs/college/setup_guide.md")
    print()
    print("🆘 Support:")
    print(f"   {college_info['contact_email']}")
    print("=" * 70)

def main():
    """Main setup function"""
    print_banner()
    
    # Check system requirements
    if not check_system_requirements():
        print("\n❌ System requirements not met. Please fix the issues above.")
        sys.exit(1)
    
    # Get college information
    college_info = get_college_info()
    
    # Get LMS configuration
    lms_config = None
    if college_info["lms_type"] != "none":
        lms_config = get_lms_config(college_info["lms_type"])
    
    # Install system dependencies
    if not install_dependencies():
        print("\n❌ Failed to install system dependencies")
        sys.exit(1)
    
    # Setup virtual environment
    if not setup_virtual_environment():
        print("\n❌ Failed to setup virtual environment")
        sys.exit(1)
    
    # Install Python packages
    if not install_python_packages():
        print("\n❌ Failed to install Python packages")
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        print("\n❌ Failed to initialize database")
        sys.exit(1)
    
    # Create configuration
    if not create_config_file(college_info, lms_config):
        print("\n❌ Failed to create configuration")
        sys.exit(1)
    
    # Download models
    if not download_models():
        print("\n❌ Failed to download AI models")
        sys.exit(1)
    
    # Create startup scripts
    if not create_startup_scripts():
        print("\n❌ Failed to create startup scripts")
        sys.exit(1)
    
    # Create documentation
    if not create_documentation(college_info):
        print("\n❌ Failed to create documentation")
        sys.exit(1)
    
    # Run initial test
    if not run_initial_test():
        print("\n❌ System test failed")
        sys.exit(1)
    
    # Print success message
    print_success_message(college_info)

if __name__ == "__main__":
    main() 