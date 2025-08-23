#!/usr/bin/env python3
"""
Process Labeled Images for Training
Works with any folder you specify
"""

import os
import sys
from pathlib import Path
import shutil
import random

def process_labels():
    """Process labeled images from any folder"""
    
    print("🔄 Label Processing for Training")
    print("=" * 50)
    
    # Ask user for folder location
    print("📁 Where are your labeled images and labels?")
    print("Options:")
    print("1. Downloads/phone-labels (if images are there too)")
    print("2. Desktop/iphone_training/organized/good_photos")
    print("3. Custom path (enter manually)")
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        main_folder = Path.home() / "Downloads" / "phone-labels"
    elif choice == "2":
        main_folder = Path.home() / "Desktop" / "iphone_training" / "organized" / "good_photos"
    elif choice == "3":
        custom_path = input("Enter full path to your folder: ").strip()
        main_folder = Path(custom_path)
    else:
        print("Invalid choice. Using Downloads/phone-labels...")
        main_folder = Path.home() / "Downloads" / "phone-labels"
    
    if not main_folder.exists():
        print(f"❌ Folder not found: {main_folder}")
        return
    
    print(f"📁 Using folder: {main_folder}")
    
    # Find images and labels
    images = list(main_folder.glob("*.jpg")) + list(main_folder.glob("*.png"))
    labels = list(main_folder.glob("*.txt"))
    
    print(f"📸 Found {len(images)} images")
    print(f"📄 Found {len(labels)} label files")
    
    if not images:
        print("❌ No images found!")
        return
    
    if not labels:
        print("❌ No label files found!")
        return
    
    print("=" * 50)
    
    # Create training directories
    train_images_path = Path("training_data/enhanced_iphone_dataset/images/train")
    val_images_path = Path("training_data/enhanced_iphone_dataset/images/val")
    train_labels_path = Path("training_data/enhanced_iphone_dataset/labels/train")
    val_labels_path = Path("training_data/enhanced_iphone_dataset/labels/val")
    
    for path in [train_images_path, val_images_path, train_labels_path, val_labels_path]:
        path.mkdir(parents=True, exist_ok=True)
    
    # Process each image
    processed_count = 0
    total_phones = 0
    
    for img_path in images:
        # Find corresponding label
        label_path = main_folder / f"{img_path.stem}.txt"
        
        if not label_path.exists():
            print(f"⚠️ No label found for: {img_path.name}")
            continue
        
        # Read label file to count phones
        try:
            with open(label_path, 'r') as f:
                lines = f.readlines()
                phone_count = len([line for line in lines if line.strip().startswith('0 ')])
                total_phones += phone_count
        except Exception as e:
            print(f"⚠️ Error reading label for {img_path.name}: {e}")
            continue
        
        # Randomly assign to train or val (80% train, 20% val)
        if random.random() < 0.8:
            dest_img_path = train_images_path / img_path.name
            dest_label_path = train_labels_path / label_path.name
        else:
            dest_img_path = val_images_path / img_path.name
            dest_label_path = val_labels_path / label_path.name
        
        # Copy image and label
        shutil.copy2(img_path, dest_img_path)
        shutil.copy2(label_path, dest_label_path)
        
        processed_count += 1
        
        if processed_count % 10 == 0:
            print(f"✅ Processed {processed_count}/{len(images)} images...")
    
    print("=" * 50)
    print(f"🎉 Processing Complete!")
    print(f"📸 Total images processed: {processed_count}")
    print(f"📱 Total phones labeled: {total_phones}")
    if processed_count > 0:
        print(f"📊 Average phones per image: {total_phones/processed_count:.1f}")
    print("=" * 50)
    
    # Count train/val split
    train_images = len(list(train_images_path.glob("*.jpg")) + list(train_images_path.glob("*.png")))
    val_images = len(list(val_images_path.glob("*.jpg")) + list(val_images_path.glob("*.png")))
    
    print(f"📁 Training images: {train_images}")
    print(f"📁 Validation images: {val_images}")
    if train_images + val_images > 0:
        print(f"📊 Split ratio: {train_images/(train_images+val_images)*100:.1f}% train, {val_images/(train_images+val_images)*100:.1f}% val")
    print("=" * 50)
    
    # Check if we have enough data
    if processed_count < 50:
        print("⚠️ Warning: Less than 50 images may not give optimal results")
    elif processed_count >= 100:
        print("✅ Excellent! 100+ images will give great accuracy")
    
    if total_phones < 100:
        print("⚠️ Warning: Less than 100 total phones may not give optimal results")
    elif total_phones >= 200:
        print("✅ Excellent! 200+ total phones will give great accuracy")
    
    print("=" * 50)
    print("🚀 Ready for enhanced training!")
    print("💡 Run: python scripts/enhanced_training.py")

if __name__ == "__main__":
    process_labels() 