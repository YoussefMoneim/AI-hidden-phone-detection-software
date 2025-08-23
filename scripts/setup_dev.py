#!/usr/bin/env python3
"""
Development Setup Script
Helps set up the development environment for the AI Camera Detection SaaS Platform
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def setup_virtual_environment():
    """Set up virtual environment"""
    if os.path.exists("venv"):
        print("✅ Virtual environment already exists")
        return True
    
    return run_command("python -m venv venv", "Creating virtual environment")

def install_dependencies():
    """Install Python dependencies"""
    # Determine the correct pip command
    if os.name == 'nt':  # Windows
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/macOS
        pip_cmd = "venv/bin/pip"
    
    return run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies")

def initialize_database():
    """Initialize the database"""
    # Determine the correct python command
    if os.name == 'nt':  # Windows
        python_cmd = "venv\\Scripts\\python"
    else:  # Unix/Linux/macOS
        python_cmd = "venv/bin/python"
    
    return run_command(f"{python_cmd} scripts/init_database.py", "Initializing database")

def create_directories():
    """Create necessary directories"""
    directories = [
        "detection_images",
        "logs",
        "data/raw",
        "data/processed",
        "models/custom"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def check_model_files():
    """Check if required model files exist"""
    model_path = Path("models/pretrained/yolov8n.pt")
    if model_path.exists():
        print(f"✅ YOLO model found: {model_path}")
        return True
    else:
        print(f"⚠️  YOLO model not found: {model_path}")
        print("   You may need to download it manually or run training scripts")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up AI Camera Detection SaaS Platform Development Environment")
    print("=" * 70)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create necessary directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Set up virtual environment
    print("\n🐍 Setting up virtual environment...")
    if not setup_virtual_environment():
        sys.exit(1)
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    if not install_dependencies():
        sys.exit(1)
    
    # Initialize database
    print("\n🗄️  Setting up database...")
    if not initialize_database():
        print("⚠️  Database initialization failed, but you can continue setup")
    
    # Check model files
    print("\n🤖 Checking AI models...")
    check_model_files()
    
    print("\n" + "=" * 70)
    print("🎉 Development environment setup completed!")
    print("\n📋 Next steps:")
    print("1. Activate virtual environment:")
    if os.name == 'nt':  # Windows
        print("   venv\\Scripts\\activate")
    else:  # Unix/Linux/macOS
        print("   source venv/bin/activate")
    
    print("2. Start the application:")
    print("   python run.py")
    
    print("3. Access the dashboard:")
    print("   http://localhost:8000/dashboard/")
    
    print("4. View API documentation:")
    print("   http://localhost:8000/docs")
    
    print("\n📚 For more information, see README.md and docs/")

if __name__ == "__main__":
    main() 