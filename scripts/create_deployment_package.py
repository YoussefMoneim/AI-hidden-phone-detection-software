#!/usr/bin/env python3
"""
Create Deployment Package for Colleges
Packages the AI Camera Detection platform for easy college deployment
"""

import os
import zipfile
import shutil
from pathlib import Path
import json
from datetime import datetime

def create_deployment_package(college_name="College"):
    """Create a deployment package for a college"""
    
    print("📦 Creating Deployment Package")
    print("=" * 50)
    
    # Create package directory
    package_name = f"ai_camera_detection_{college_name.lower().replace(' ', '_')}"
    package_dir = Path(f"deployment_packages/{package_name}")
    package_dir.mkdir(parents=True, exist_ok=True)
    
    # Files to include in deployment
    include_files = [
        # Core application files
        "src/",
        "templates/",
        "config.py",
        "run.py",
        "requirements.txt",
        "README.md",
        ".gitignore",
        
        # Scripts
        "scripts/one_click_setup.py",
        "scripts/init_database.py",
        "scripts/setup_dev.py",
        
        # Documentation
        "docs/COLLEGE_DEPLOYMENT_GUIDE.md",
        "docs/PROJECT_STRUCTURE.md",
        
        # Models directory (empty, will be downloaded)
        "models/",
        
        # Data directory (empty, will be created)
        "data/",
    ]
    
    # Files to exclude
    exclude_patterns = [
        "venv/",
        "*.db",
        "detection_images/",
        "alembic/",
        "alembic.ini",
        "__pycache__/",
        "*.pyc",
        ".DS_Store",
        "deployment_packages/",
        "tests/",
        "*.log",
    ]
    
    print(f"📁 Creating package: {package_name}")
    
    # Copy files to package directory
    for file_path in include_files:
        source = Path(file_path)
        destination = package_dir / file_path
        
        if source.exists():
            if source.is_dir():
                # Copy directory
                if destination.exists():
                    shutil.rmtree(destination)
                shutil.copytree(source, destination)
                print(f"✅ Copied directory: {file_path}")
            else:
                # Copy file
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
                print(f"✅ Copied file: {file_path}")
        else:
            print(f"⚠️  File not found: {file_path}")
    
    # Create college-specific README
    create_college_readme(package_dir, college_name)
    
    # Create deployment instructions
    create_deployment_instructions(package_dir, college_name)
    
    # Create zip file
    zip_filename = f"{package_name}_{datetime.now().strftime('%Y%m%d')}.zip"
    zip_path = Path("deployment_packages") / zip_filename
    
    print(f"\n📦 Creating zip file: {zip_filename}")
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(package_dir):
            # Skip excluded patterns
            dirs[:] = [d for d in dirs if not any(pattern in root for pattern in exclude_patterns)]
            
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(package_dir)
                zipf.write(file_path, arcname)
                print(f"📄 Added to zip: {arcname}")
    
    # Clean up package directory
    shutil.rmtree(package_dir)
    
    print(f"\n🎉 Deployment package created successfully!")
    print(f"📁 Location: deployment_packages/{zip_filename}")
    print(f"📏 Size: {zip_path.stat().st_size / (1024*1024):.1f} MB")
    
    return zip_path

def create_college_readme(package_dir, college_name):
    """Create college-specific README"""
    
    readme_content = f"""# AI Camera Detection - {college_name}

## 🎓 Quick Start Guide

This package contains everything needed to deploy the AI Camera Detection platform for {college_name}.

### 📋 Prerequisites

- Python 3.8 or higher
- 5GB+ available disk space
- Internet connection
- Basic IT knowledge

### 🚀 Installation

1. **Extract the package**
   ```bash
   unzip ai_camera_detection_{college_name.lower().replace(' ', '_')}.zip
   cd ai_camera_detection_{college_name.lower().replace(' ', '_')}
   ```

2. **Run the setup script**
   ```bash
   python scripts/one_click_setup.py
   ```

3. **Follow the setup wizard**
   - Enter college information
   - Configure LMS integration
   - Wait for installation to complete

4. **Start the platform**
   ```bash
   # Linux/Mac
   ./start_platform.sh
   
   # Windows
   start_platform.bat
   ```

5. **Access the dashboard**
   - URL: http://localhost:8000/dashboard/
   - Default credentials: admin/admin123

### 📚 Documentation

- **Setup Guide**: docs/COLLEGE_DEPLOYMENT_GUIDE.md
- **Project Structure**: docs/PROJECT_STRUCTURE.md
- **Configuration**: config.py

### 🆘 Support

For technical support:
- Email: support@aicameradetection.com
- Phone: +1-800-AI-CAMERA
- Documentation: docs.aicameradetection.com

### 🔒 Security Notes

- Change default admin password immediately
- Configure SSL for production use
- Set up proper firewall rules
- Regular backups recommended

---

**Package created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Version**: 1.0.0
"""
    
    readme_path = package_dir / "README.md"
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    
    print(f"✅ Created college-specific README")

def create_deployment_instructions(package_dir, college_name):
    """Create deployment instructions"""
    
    instructions_content = f"""# Deployment Instructions for {college_name}

## 📋 Pre-Deployment Checklist

### System Requirements
- [ ] Python 3.8+ installed
- [ ] 5GB+ disk space available
- [ ] Internet connection stable
- [ ] Server accessible
- [ ] Camera hardware ready

### College Information Needed
- [ ] College name: {college_name}
- [ ] Contact email: [TO BE FILLED]
- [ ] IT contact: [TO BE FILLED]
- [ ] LMS type: [Canvas/Blackboard/Moodle/None]
- [ ] LMS API credentials: [IF APPLICABLE]
- [ ] Number of exam rooms: [COUNT]
- [ ] Camera specifications: [DETAILS]

## 🚀 Deployment Steps

### Step 1: Extract and Prepare
```bash
# Extract the package
unzip ai_camera_detection_{college_name.lower().replace(' ', '_')}.zip
cd ai_camera_detection_{college_name.lower().replace(' ', '_')}

# Verify contents
ls -la
```

### Step 2: Run Setup Script
```bash
# Run the one-click setup
python scripts/one_click_setup.py
```

### Step 3: Configure System
```bash
# Start the platform
./start_platform.sh

# Access dashboard
open http://localhost:8000/dashboard/
```

### Step 4: Post-Setup Configuration
1. Change default admin password
2. Add exam room cameras
3. Configure LMS integration
4. Test detection system
5. Train faculty users

## 📞 Support Contacts

**Technical Support**
- Email: support@aicameradetection.com
- Phone: +1-800-AI-CAMERA (option 2)
- Hours: 24/7

**Sales Support**
- Email: sales@aicameradetection.com
- Phone: +1-800-AI-CAMERA (option 1)
- Hours: 9AM-5PM EST

## 🔧 Troubleshooting

### Common Issues
1. **Python not found**: Install Python 3.8+
2. **Permission denied**: Run with sudo (Linux/Mac)
3. **Port 8000 in use**: Change port in config.py
4. **Camera not detected**: Check USB connections

### Log Files
- Application logs: logs/app.log
- Error logs: logs/error.log
- Access logs: logs/access.log

---

**Deployment Package**: {college_name}
**Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    instructions_path = package_dir / "DEPLOYMENT_INSTRUCTIONS.md"
    with open(instructions_path, 'w') as f:
        f.write(instructions_content)
    
    print(f"✅ Created deployment instructions")

def main():
    """Main function"""
    print("🎓 AI Camera Detection - Deployment Package Creator")
    print("=" * 60)
    
    # Get college name
    college_name = input("Enter college name: ").strip()
    if not college_name:
        college_name = "Demo College"
    
    # Create deployment package
    zip_path = create_deployment_package(college_name)
    
    print("\n" + "=" * 60)
    print("🎉 Deployment package ready!")
    print("=" * 60)
    print(f"📁 Package: {zip_path}")
    print(f"📧 Send to: {college_name}")
    print(f"📋 Include: Deployment instructions and support contacts")
    print("=" * 60)

if __name__ == "__main__":
    main() 