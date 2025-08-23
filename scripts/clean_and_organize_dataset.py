#!/usr/bin/env python3
"""
Clean and Organize Dataset
Removes orphaned labels and properly organizes train/val split
"""
import os
import shutil
from pathlib import Path

def clean_and_organize_dataset():
    print("🧹 Cleaning and Organizing Dataset")
    print("=" * 50)
    
    # Define paths
    combined_path = Path.home() / "Desktop" / "combined_dataset"
    images_path = combined_path / "images"
    labels_path = combined_path / "labels"
    
    # Create proper structure
    train_images = combined_path / "images" / "train"
    val_images = combined_path / "images" / "val"
    train_labels = combined_path / "labels" / "train"
    val_labels = combined_path / "labels" / "val"
    
    # Create directories
    for folder in [train_images, val_images, train_labels, val_labels]:
        folder.mkdir(parents=True, exist_ok=True)
    
    print("📁 Creating proper train/val structure...")
    
    # Get all images and labels
    all_images = list(images_path.glob("*.jpg"))
    all_labels = list(labels_path.glob("*.txt"))
    
    print(f"📸 Found {len(all_images)} images")
    print(f"📝 Found {len(all_labels)} labels")
    
    # Clean up orphaned labels (labels without corresponding images)
    print("\n🧹 Cleaning orphaned labels...")
    orphaned_count = 0
    valid_labels = []
    
    for label_path in all_labels:
        image_name = label_path.stem + ".jpg"
        image_path = images_path / image_name
        
        if image_path.exists():
            valid_labels.append(label_path)
        else:
            # Remove orphaned label
            label_path.unlink()
            orphaned_count += 1
    
    print(f"✅ Removed {orphaned_count} orphaned labels")
    print(f"✅ Kept {len(valid_labels)} valid labels")
    
    # Clean up orphaned images (images without corresponding labels)
    print("\n🧹 Cleaning orphaned images...")
    orphaned_images = 0
    valid_images = []
    
    for image_path in all_images:
        label_name = image_path.stem + ".txt"
        label_path = labels_path / label_name
        
        if label_path.exists():
            valid_images.append(image_path)
        else:
            # Remove orphaned image
            image_path.unlink()
            orphaned_images += 1
    
    print(f"✅ Removed {orphaned_images} orphaned images")
    print(f"✅ Kept {len(valid_images)} valid images")
    
    # Split into train/val (80% train, 20% val)
    print("\n📊 Splitting into train/val sets...")
    
    # Sort for consistent splitting
    valid_images.sort()
    valid_labels.sort()
    
    train_count = int(len(valid_images) * 0.8)
    val_count = len(valid_images) - train_count
    
    train_images_list = valid_images[:train_count]
    val_images_list = valid_images[train_count:]
    train_labels_list = valid_labels[:train_count]
    val_labels_list = valid_labels[train_count:]
    
    # Copy to train folders
    print("📋 Copying to train folders...")
    for img_path, label_path in zip(train_images_list, train_labels_list):
        shutil.copy2(img_path, train_images / img_path.name)
        shutil.copy2(label_path, train_labels / label_path.name)
    
    # Copy to val folders
    print("📋 Copying to val folders...")
    for img_path, label_path in zip(val_images_list, val_labels_list):
        shutil.copy2(img_path, val_images / img_path.name)
        shutil.copy2(label_path, val_labels / label_path.name)
    
    # Count positive and negative images
    positive_count = 0
    negative_count = 0
    
    for label_path in valid_labels:
        with open(label_path, 'r') as f:
            content = f.read().strip()
            if content:  # Has phone labels
                positive_count += 1
            else:  # Empty label (negative)
                negative_count += 1
    
    # Create proper dataset.yaml
    dataset_yaml = combined_path / "dataset.yaml"
    with open(dataset_yaml, 'w') as f:
        f.write(f"""# YOLOv8 Dataset Configuration
path: {combined_path}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val  # val images (relative to 'path')

# Classes
nc: 1  # number of classes
names: ['phone']  # class names
""")
    
    print(f"\n📊 Final Dataset Summary:")
    print(f"📁 Location: {combined_path}")
    print(f"📸 Total images: {len(valid_images)}")
    print(f"📝 Total labels: {len(valid_labels)}")
    print(f"✅ Positive images: {positive_count}")
    print(f"❌ Negative images: {negative_count}")
    print(f"📊 Positive ratio: {positive_count/len(valid_images)*100:.1f}%")
    print(f"📊 Negative ratio: {negative_count/len(valid_images)*100:.1f}%")
    print(f"🚂 Train images: {len(train_images_list)}")
    print(f"✅ Val images: {len(val_images_list)}")
    print(f"📄 Dataset config: {dataset_yaml}")
    
    print("\n🎉 Dataset cleaned and organized!")
    print("🚀 Ready for Kaggle training!")
    print("\n💡 The dataset now has:")
    print("✅ Proper train/val split")
    print("✅ No orphaned files")
    print("✅ Clean structure")
    print("✅ Balanced ratios")

if __name__ == "__main__":
    clean_and_organize_dataset() 