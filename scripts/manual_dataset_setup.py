#!/usr/bin/env python3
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
    dataset_path = "Users/test_account/Downloads/archive"
    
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
    
    print(f"\n🔄 Preparing dataset from: {dataset_path}")
    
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
