#!/usr/bin/env python3
"""
Setup Kaggle Authentication and Dataset Access
"""

import os
import json
from pathlib import Path

def setup_kaggle_auth():
    """Setup Kaggle authentication"""
    print("🔐 Setting up Kaggle Authentication")
    print("=" * 50)
    
    # Create .kaggle directory
    kaggle_dir = Path.home() / ".kaggle"
    kaggle_dir.mkdir(exist_ok=True)
    
    print("📋 To access your Kaggle dataset, you need to:")
    print("1. Go to https://www.kaggle.com/settings/account")
    print("2. Scroll down to 'API' section")
    print("3. Click 'Create New API Token'")
    print("4. Download the kaggle.json file")
    print("5. Place it in ~/.kaggle/kaggle.json")
    
    # Check if kaggle.json already exists
    kaggle_json = kaggle_dir / "kaggle.json"
    
    if kaggle_json.exists():
        print(f"\n✅ Found existing kaggle.json at: {kaggle_json}")
        return True
    else:
        print(f"\n📁 Expected location: {kaggle_json}")
        print("❌ kaggle.json not found")
        
        # Create a template
        template = {
            "username": "your_kaggle_username",
            "key": "your_kaggle_api_key"
        }
        
        template_path = kaggle_dir / "kaggle_template.json"
        with open(template_path, 'w') as f:
            json.dump(template, f, indent=2)
        
        print(f"📝 Template created at: {template_path}")
        print("   Copy this file to kaggle.json and fill in your credentials")
        
        return False

def create_manual_download_script():
    """Create a script for manual dataset download"""
    script_content = '''#!/usr/bin/env python3
"""
Manual Dataset Download Script
Use this if you prefer to download the dataset manually
"""

import os
import shutil
from pathlib import Path
import zipfile

def setup_manual_dataset():
    """Setup dataset manually"""
    print("📥 Manual Dataset Setup")
    print("=" * 40)
    
    print("📋 Instructions:")
    print("1. Go to: https://www.kaggle.com/datasets/yousefahmed2005/real-photos")
    print("2. Click 'Download' button")
    print("3. Extract the ZIP file to a folder")
    print("4. Update the dataset_path variable below")
    
    # Update this path to where you extracted the dataset
    dataset_path = "path/to/your/extracted/dataset"
    
    if os.path.exists(dataset_path):
        print(f"✅ Dataset found at: {dataset_path}")
        return dataset_path
    else:
        print(f"❌ Dataset not found at: {dataset_path}")
        print("Please update the dataset_path variable in this script")
        return None

def prepare_dataset(dataset_path):
    """Prepare the dataset for training"""
    if not dataset_path:
        return
    
    print(f"\\n🔄 Preparing dataset from: {dataset_path}")
    
    # Create YOLO structure
    output_dir = "manual_kaggle_dataset"
    output_path = Path(output_dir)
    
    train_img_dir = output_path / "train" / "images"
    train_label_dir = output_path / "train" / "labels"
    val_img_dir = output_path / "val" / "images"
    val_label_dir = output_path / "val" / "labels"
    
    # Create directories
    for dir_path in [train_img_dir, train_label_dir, val_img_dir, val_label_dir]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    # Process files
    processed = 0
    for root, dirs, files in os.walk(dataset_path):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                # Find corresponding label
                img_path = Path(root) / file
                label_path = img_path.with_suffix('.txt')
                
                if label_path.exists():
                    # Copy to train or val
                    if processed % 5 == 0:  # 20% for validation
                        dst_img = val_img_dir / file
                        dst_label = val_label_dir / label_path.name
                    else:
                        dst_img = train_img_dir / file
                        dst_label = train_label_dir / label_path.name
                    
                    shutil.copy2(img_path, dst_img)
                    shutil.copy2(label_path, dst_label)
                    processed += 1
    
    print(f"✅ Processed {processed} image-label pairs")
    
    # Create dataset.yaml
    yaml_content = f"""path: {output_path.absolute()}
train: train/images
val: val/images
nc: 3
names: ['phone', 'watch', 'calculator']
"""
    
    yaml_path = output_path / "dataset.yaml"
    with open(yaml_path, 'w') as f:
        f.write(yaml_content)
    
    print(f"📄 Dataset config: {yaml_path}")
    return str(output_path.absolute())

if __name__ == "__main__":
    dataset_path = setup_manual_dataset()
    if dataset_path:
        prepare_dataset(dataset_path)
'''
    
    with open("manual_dataset_setup.py", 'w') as f:
        f.write(script_content)
    
    print("📝 Manual setup script created: manual_dataset_setup.py")

def create_alternative_training_script():
    """Create an alternative training script that can work with existing data"""
    script_content = '''#!/usr/bin/env python3
"""
Alternative Training Script
Can work with existing data or manually downloaded Kaggle dataset
"""

import os
from ultralytics import YOLO
from pathlib import Path

def find_dataset():
    """Find available dataset"""
    possible_paths = [
        "kaggle_dataset/dataset.yaml",
        "manual_kaggle_dataset/dataset.yaml",
        "quick_dataset/dataset.yaml"
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            print(f"✅ Found dataset: {path}")
            return path
    
    print("❌ No dataset found")
    print("Available options:")
    print("1. Run: python download_kaggle_dataset.py (after setting up Kaggle auth)")
    print("2. Run: python manual_dataset_setup.py (for manual download)")
    print("3. Use existing quick_dataset")
    return None

def train_model(dataset_yaml):
    """Train the model"""
    print("🚀 Starting Training")
    print("=" * 40)
    
    # Initialize model
    model = YOLO('yolov8n.pt')
    
    # Training configuration
    config = {
        'data': dataset_yaml,
        'epochs': 50,  # Reduced for faster training
        'imgsz': 640,
        'batch': 8,    # Reduced batch size
        'device': 'auto',
        'patience': 15,
        'save': True,
        'save_period': 10
    }
    
    print("📋 Training Configuration:")
    for key, value in config.items():
        print(f"  {key}: {value}")
    
    # Start training
    try:
        results = model.train(**config)
        print(f"✅ Training completed!")
        print(f"📁 Model saved to: {results.save_dir}")
        return results.save_dir
    except Exception as e:
        print(f"❌ Training failed: {e}")
        return None

def main():
    """Main function"""
    print("📱 Alternative Training Script")
    print("=" * 40)
    
    # Find dataset
    dataset_yaml = find_dataset()
    if not dataset_yaml:
        return
    
    # Train model
    model_path = train_model(dataset_yaml)
    
    if model_path:
        print(f"\\n🎉 Training completed successfully!")
        print(f"📁 Model location: {model_path}")
        print("\\n🧪 To test the model:")
        print(f"   python simple_phone_test.py --model {model_path}")

if __name__ == "__main__":
    main()
'''
    
    with open("alternative_training.py", 'w') as f:
        f.write(script_content)
    
    print("📝 Alternative training script created: alternative_training.py")

def main():
    """Main function"""
    print("🔧 Kaggle Dataset Setup")
    print("=" * 50)
    
    # Setup authentication
    auth_ready = setup_kaggle_auth()
    
    if auth_ready:
        print("\n✅ Kaggle authentication is ready!")
        print("🚀 You can now run: python download_kaggle_dataset.py")
    else:
        print("\n⚠️  Please set up Kaggle authentication first")
    
    # Create alternative scripts
    create_manual_download_script()
    create_alternative_training_script()
    
    print("\n📋 Available options:")
    print("1. Set up Kaggle auth and run: python download_kaggle_dataset.py")
    print("2. Download manually and run: python manual_dataset_setup.py")
    print("3. Use existing data and run: python alternative_training.py")

if __name__ == "__main__":
    main() 