#!/usr/bin/env python3
"""
Download and prepare Kaggle dataset for phone detection training
"""

import kagglehub
import os
import shutil
from pathlib import Path
import json
from datetime import datetime

def download_kaggle_dataset():
    """Download the real photos dataset from Kaggle"""
    print("📥 Downloading Kaggle dataset...")
    
    try:
        # Download latest version of the dataset
        path = kagglehub.dataset_download("yousefahmed2005/real-photos")
        print(f"✅ Dataset downloaded to: {path}")
        
        return path
        
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")
        return None

def analyze_dataset_structure(dataset_path):
    """Analyze the structure of the downloaded dataset"""
    print(f"\n🔍 Analyzing dataset structure at: {dataset_path}")
    
    dataset_info = {
        'path': dataset_path,
        'images': [],
        'labels': [],
        'classes': set(),
        'total_files': 0
    }
    
    # Walk through the dataset directory
    for root, dirs, files in os.walk(dataset_path):
        for file in files:
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, dataset_path)
            
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                dataset_info['images'].append(rel_path)
            elif file.lower().endswith('.txt'):
                dataset_info['labels'].append(rel_path)
            
            dataset_info['total_files'] += 1
    
    print(f"📊 Dataset Analysis:")
    print(f"  Total files: {dataset_info['total_files']}")
    print(f"  Images: {len(dataset_info['images'])}")
    print(f"  Labels: {len(dataset_info['labels'])}")
    
    return dataset_info

def prepare_yolo_dataset(dataset_info, output_dir="kaggle_dataset"):
    """Prepare the dataset in YOLO format for training"""
    print(f"\n🔄 Preparing YOLO dataset in: {output_dir}")
    
    # Create output directory structure
    output_path = Path(output_dir)
    train_img_dir = output_path / "train" / "images"
    train_label_dir = output_path / "train" / "labels"
    val_img_dir = output_path / "val" / "images"
    val_label_dir = output_path / "val" / "labels"
    
    # Create directories
    for dir_path in [train_img_dir, train_label_dir, val_img_dir, val_label_dir]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    # Class mapping (assuming your dataset has phone-related classes)
    class_mapping = {
        'phone': 0,
        'cell_phone': 0,
        'mobile': 0,
        'smartphone': 0,
        'watch': 1,
        'smartwatch': 1,
        'calculator': 2,
        'calc': 2
    }
    
    # Process images and labels
    processed_count = 0
    train_count = 0
    val_count = 0
    
    for img_file in dataset_info['images']:
        # Find corresponding label file
        img_name = Path(img_file).stem
        label_file = None
        
        for label in dataset_info['labels']:
            if Path(label).stem == img_name:
                label_file = label
                break
        
        if label_file:
            # Copy image
            src_img = Path(dataset_info['path']) / img_file
            src_label = Path(dataset_info['path']) / label_file
            
            # Determine train/val split (80/20)
            if processed_count % 5 == 0:  # 20% for validation
                dst_img = val_img_dir / Path(img_file).name
                dst_label = val_label_dir / Path(label_file).name
                val_count += 1
            else:
                dst_img = train_img_dir / Path(img_file).name
                dst_label = train_label_dir / Path(label_file).name
                train_count += 1
            
            # Copy files
            shutil.copy2(src_img, dst_img)
            shutil.copy2(src_label, dst_label)
            
            processed_count += 1
    
    print(f"✅ Dataset prepared:")
    print(f"  Training images: {train_count}")
    print(f"  Validation images: {val_count}")
    print(f"  Total processed: {processed_count}")
    
    # Create dataset.yaml file
    dataset_config = {
        'path': str(output_path.absolute()),
        'train': 'train/images',
        'val': 'val/images',
        'nc': 3,  # number of classes
        'names': ['phone', 'watch', 'calculator']
    }
    
    yaml_path = output_path / "dataset.yaml"
    with open(yaml_path, 'w') as f:
        f.write(f"path: {dataset_config['path']}\n")
        f.write(f"train: {dataset_config['train']}\n")
        f.write(f"val: {dataset_config['val']}\n")
        f.write(f"nc: {dataset_config['nc']}\n")
        f.write(f"names: {dataset_config['names']}\n")
    
    print(f"📄 Dataset config saved to: {yaml_path}")
    
    return str(output_path.absolute())

def create_enhanced_training_script(dataset_path):
    """Create an enhanced training script using the Kaggle dataset"""
    script_content = f'''#!/usr/bin/env python3
"""
Enhanced YOLOv8 Training with Kaggle Dataset
Uses real photos dataset for improved phone detection
"""

import os
from ultralytics import YOLO
import yaml
from datetime import datetime

def train_enhanced_model():
    """Train YOLOv8 model with Kaggle dataset"""
    print("🚀 Starting Enhanced Training with Kaggle Dataset")
    print("=" * 60)
    
    # Load dataset configuration
    dataset_yaml = "{dataset_path}/dataset.yaml"
    
    if not os.path.exists(dataset_yaml):
        print(f"❌ Dataset config not found: {{dataset_yaml}}")
        return
    
    # Initialize model
    model = YOLO('yolov8n.pt')  # Start with nano model
    
    # Training configuration
    training_config = {{
        'data': dataset_yaml,
        'epochs': 100,
        'imgsz': 640,
        'batch': 16,
        'device': 'auto',
        'workers': 4,
        'patience': 20,
        'save': True,
        'save_period': 10,
        'cache': False,
        'lr0': 0.01,
        'lrf': 0.01,
        'momentum': 0.937,
        'weight_decay': 0.0005,
        'warmup_epochs': 3.0,
        'warmup_momentum': 0.8,
        'warmup_bias_lr': 0.1,
        'box': 7.5,
        'cls': 0.5,
        'dfl': 1.5,
        'pose': 12.0,
        'kobj': 1.0,
        'label_smoothing': 0.0,
        'nbs': 64,
        'overlap_mask': True,
        'mask_ratio': 4,
        'dropout': 0.0,
        'val': True,
        'plots': True
    }}
    
    print("📋 Training Configuration:")
    for key, value in training_config.items():
        print(f"  {{key}}: {{value}}")
    
    # Start training
    print("\\n🎯 Starting training...")
    start_time = datetime.now()
    
    try:
        results = model.train(**training_config)
        
        end_time = datetime.now()
        training_duration = end_time - start_time
        
        print(f"\\n✅ Training completed!")
        print(f"⏱️  Duration: {{training_duration}}")
        print(f"📁 Model saved to: {{results.save_dir}}")
        
        # Save training summary
        summary = {{
            'dataset_path': "{dataset_path}",
            'training_start': start_time.isoformat(),
            'training_end': end_time.isoformat(),
            'duration': str(training_duration),
            'model_path': results.save_dir,
            'config': training_config
        }}
        
        summary_file = f"training_summary_{{datetime.now().strftime('%Y%m%d_%H%M%S')}}.json"
        with open(summary_file, 'w') as f:
            yaml.dump(summary, f, default_flow_style=False)
        
        print(f"📄 Training summary saved to: {{summary_file}}")
        
        return results.save_dir
        
    except Exception as e:
        print(f"❌ Training failed: {{e}}")
        return None

if __name__ == "__main__":
    train_enhanced_model()
'''
    
    script_path = "train_with_kaggle_dataset.py"
    with open(script_path, 'w') as f:
        f.write(script_content)
    
    print(f"📝 Enhanced training script created: {script_path}")
    return script_path

def main():
    """Main function to download and prepare the dataset"""
    print("📱 Kaggle Dataset Integration for Phone Detection")
    print("=" * 60)
    
    # Download dataset
    dataset_path = download_kaggle_dataset()
    if not dataset_path:
        return
    
    # Analyze dataset structure
    dataset_info = analyze_dataset_structure(dataset_path)
    
    # Prepare YOLO dataset
    yolo_dataset_path = prepare_yolo_dataset(dataset_info)
    
    # Create enhanced training script
    training_script = create_enhanced_training_script(yolo_dataset_path)
    
    print(f"\n🎉 Dataset integration completed!")
    print(f"📁 Dataset location: {yolo_dataset_path}")
    print(f"📝 Training script: {training_script}")
    print(f"\n🚀 To start training, run:")
    print(f"   python {training_script}")

if __name__ == "__main__":
    main() 