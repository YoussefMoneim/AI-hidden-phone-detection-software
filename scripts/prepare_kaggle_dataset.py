#!/usr/bin/env python3
"""
Prepare Dataset for Kaggle Training
Clean up unlabeled images and organize the dataset
"""
import os
import shutil
from pathlib import Path
import zipfile

def prepare_kaggle_dataset():
    print("🚀 Preparing Dataset for Kaggle Training")
    print("=" * 50)
    
    # Define paths
    advanced_path = Path.home() / "Desktop" / "advanced_training"
    labels_dir = Path.home() / "Desktop" / "phone_labels"
    negative_path = Path.home() / "Desktop" / "iphone_training" / "negative_images"
    kaggle_dataset = Path.home() / "Desktop" / "kaggle_phone_dataset"
    
    # Create Kaggle dataset structure
    kaggle_dataset.mkdir(exist_ok=True)
    
    # Create YOLO structure
    images_train = kaggle_dataset / "images" / "train"
    images_val = kaggle_dataset / "images" / "val"
    labels_train = kaggle_dataset / "labels" / "train"
    labels_val = kaggle_dataset / "labels" / "val"
    
    for folder in [images_train, images_val, labels_train, labels_val]:
        folder.mkdir(parents=True, exist_ok=True)
    
    print("📁 Created Kaggle dataset structure")
    
    # Get all positive images
    positive_folders = ["phone_on_desk", "phone_in_hand", "phone_hidden", "phone_edge", "phone_partial"]
    all_positive_images = []
    
    for folder in positive_folders:
        folder_path = advanced_path / folder
        if folder_path.exists():
            images = list(folder_path.glob("*.jpg"))
            all_positive_images.extend(images)
    
    print(f"📸 Found {len(all_positive_images)} total positive images")
    
    # Get labeled images
    labeled_images = set()
    for label_file in labels_dir.glob("*.txt"):
        labeled_images.add(label_file.stem)
    
    print(f"✅ Found {len(labeled_images)} labeled images")
    
    # Filter to only labeled images
    labeled_positive_images = [img for img in all_positive_images if img.stem in labeled_images]
    
    print(f"📝 Using {len(labeled_positive_images)} labeled positive images")
    
    # Get negative images
    negative_images = []
    if negative_path.exists():
        negative_images = list(negative_path.glob("*.jpg"))
    
    print(f"❌ Found {len(negative_images)} negative images")
    
    # Split data (80% train, 20% val)
    total_positive = len(labeled_positive_images)
    train_count = int(total_positive * 0.8)
    
    train_positive = labeled_positive_images[:train_count]
    val_positive = labeled_positive_images[train_count:]
    
    total_negative = len(negative_images)
    train_negative_count = int(total_negative * 0.8)
    
    train_negative = negative_images[:train_negative_count]
    val_negative = negative_images[train_negative_count:]
    
    print(f"📊 Split: {len(train_positive)} train positive, {len(val_positive)} val positive")
    print(f"📊 Split: {len(train_negative)} train negative, {len(val_negative)} val negative")
    
    # Copy positive images and labels
    print("📋 Copying positive images and labels...")
    
    for i, img_path in enumerate(train_positive):
        # Copy image
        shutil.copy2(img_path, images_train / img_path.name)
        
        # Copy label
        label_path = labels_dir / f"{img_path.stem}.txt"
        if label_path.exists():
            shutil.copy2(label_path, labels_train / f"{img_path.stem}.txt")
    
    for i, img_path in enumerate(val_positive):
        # Copy image
        shutil.copy2(img_path, images_val / img_path.name)
        
        # Copy label
        label_path = labels_dir / f"{img_path.stem}.txt"
        if label_path.exists():
            shutil.copy2(label_path, labels_val / f"{img_path.stem}.txt")
    
    # Copy negative images (with empty labels)
    print("📋 Copying negative images...")
    
    for img_path in train_negative:
        shutil.copy2(img_path, images_train / img_path.name)
        # Create empty label file
        empty_label = labels_train / f"{img_path.stem}.txt"
        empty_label.touch()
    
    for img_path in val_negative:
        shutil.copy2(img_path, images_val / img_path.name)
        # Create empty label file
        empty_label = labels_val / f"{img_path.stem}.txt"
        empty_label.touch()
    
    # Create dataset.yaml
    dataset_yaml = kaggle_dataset / "dataset.yaml"
    with open(dataset_yaml, 'w') as f:
        f.write(f"""# YOLOv8 Dataset Configuration
path: {kaggle_dataset}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val  # val images (relative to 'path')

# Classes
nc: 1  # number of classes
names: ['phone']  # class names
""")
    
    print("📄 Created dataset.yaml")
    
    # Create zip file for Kaggle
    zip_path = Path.home() / "Desktop" / "phone_dataset_kaggle.zip"
    
    print("🗜️ Creating zip file for Kaggle...")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in kaggle_dataset.rglob('*'):
            if file_path.is_file():
                arcname = file_path.relative_to(kaggle_dataset)
                zipf.write(file_path, arcname)
    
    # Print summary
    print("\n" + "=" * 50)
    print("🎉 Dataset Preparation Complete!")
    print("=" * 50)
    print(f"📦 Kaggle dataset: {kaggle_dataset}")
    print(f"📦 Zip file: {zip_path}")
    print(f"📊 Training images: {len(train_positive) + len(train_negative)}")
    print(f"📊 Validation images: {len(val_positive) + len(val_negative)}")
    print(f"📊 Total images: {len(train_positive) + len(val_positive) + len(train_negative) + len(val_negative)}")
    print(f"📊 Positive images: {len(train_positive) + len(val_positive)}")
    print(f"📊 Negative images: {len(train_negative) + len(val_negative)}")
    print("\n🚀 Ready for Kaggle upload!")
    print("💡 Upload the zip file to Kaggle and extract it in your notebook")

if __name__ == "__main__":
    prepare_kaggle_dataset() 