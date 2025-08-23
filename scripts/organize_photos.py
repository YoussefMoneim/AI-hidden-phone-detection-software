#!/usr/bin/env python3
"""
Photo Organizer for iPhone Training
Helps organize and filter captured photos
"""

import os
import sys
import shutil
from pathlib import Path
import cv2

def organize_photos():
    """Organize and filter captured photos"""
    
    print("📁 iPhone Photo Organizer")
    print("=" * 50)
    print("This helps organize your captured photos for training")
    print("=" * 50)
    
    # Define paths
    desktop_path = Path.home() / "Desktop" / "iphone_training"
    auto_capture_path = desktop_path / "auto_capture"
    manual_capture_path = desktop_path
    
    # Create organized folders
    organized_path = desktop_path / "organized"
    good_photos_path = organized_path / "good_photos"
    blurry_photos_path = organized_path / "blurry_photos"
    training_ready_path = organized_path / "training_ready"
    
    for path in [organized_path, good_photos_path, blurry_photos_path, training_ready_path]:
        path.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 Organized folders created in: {organized_path}")
    print("=" * 50)
    
    # Find all photos
    all_photos = []
    
    # Check auto_capture folder
    if auto_capture_path.exists():
        auto_photos = list(auto_capture_path.glob("*.jpg")) + list(auto_capture_path.glob("*.png"))
        all_photos.extend(auto_photos)
        print(f"📸 Found {len(auto_photos)} photos in auto_capture folder")
    
    # Check manual capture folder
    if manual_capture_path.exists():
        manual_photos = list(manual_capture_path.glob("*.jpg")) + list(manual_capture_path.glob("*.png"))
        # Filter out photos that are already in auto_capture
        manual_photos = [p for p in manual_photos if p.parent == manual_capture_path]
        all_photos.extend(manual_photos)
        print(f"📸 Found {len(manual_photos)} photos in manual capture folder")
    
    if not all_photos:
        print("❌ No photos found!")
        print("💡 Run the photo capture script first:")
        print("   python scripts/auto_photo_capture.py")
        return
    
    print(f"📸 Total photos found: {len(all_photos)}")
    print("=" * 50)
    
    # Quick blur detection
    print("🔍 Analyzing photos for blur...")
    blurry_count = 0
    good_count = 0
    
    for photo_path in all_photos:
        try:
            # Read image
            img = cv2.imread(str(photo_path))
            if img is None:
                continue
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Calculate Laplacian variance (blur detection)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Determine if blurry (threshold can be adjusted)
            if laplacian_var < 100:  # Lower value = more blurry
                # Move to blurry folder
                dest_path = blurry_photos_path / photo_path.name
                shutil.copy2(photo_path, dest_path)
                blurry_count += 1
            else:
                # Move to good photos folder
                dest_path = good_photos_path / photo_path.name
                shutil.copy2(photo_path, dest_path)
                good_count += 1
                
        except Exception as e:
            print(f"⚠️ Error processing {photo_path.name}: {e}")
            continue
    
    print(f"✅ Analysis complete!")
    print(f"📸 Good photos: {good_count}")
    print(f"📸 Blurry photos: {blurry_count}")
    print("=" * 50)
    
    # Create training dataset structure
    print("📁 Creating training dataset structure...")
    
    training_dirs = [
        "training_data/professional_iphone_dataset/images/train",
        "training_data/professional_iphone_dataset/images/val",
        "training_data/professional_iphone_dataset/images/test",
        "training_data/professional_iphone_dataset/labels/train",
        "training_data/professional_iphone_dataset/labels/val",
        "training_data/professional_iphone_dataset/labels/test"
    ]
    
    for dir_path in training_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print("✅ Training dataset structure created")
    print("=" * 50)
    
    # Instructions for manual organization
    print("📋 Manual Organization Instructions:")
    print("1. Go to: Desktop/iphone_training/organized/")
    print("2. Review photos in 'good_photos' folder")
    print("3. Delete any remaining blurry/bad photos")
    print("4. Move best photos to 'training_ready' folder")
    print("5. Organize into train/val/test sets:")
    print("   - 80% to training_data/professional_iphone_dataset/images/train/")
    print("   - 10% to training_data/professional_iphone_dataset/images/val/")
    print("   - 10% to training_data/professional_iphone_dataset/images/test/")
    print("=" * 50)
    
    print("🎉 Photo organization complete!")
    print(f"📁 Check: {organized_path}")
    print("💡 Next: Create labels using makesense.ai")

if __name__ == "__main__":
    organize_photos() 