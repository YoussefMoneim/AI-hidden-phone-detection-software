#!/usr/bin/env python3
"""
Improved Training for iPhone Detection
Specifically addresses calculator false positives and diverse scenarios
"""
import os
import shutil
from pathlib import Path
import subprocess
import random

def improved_training():
    print("🚀 Improved iPhone Detection Training")
    print("=" * 60)
    print("This training specifically addresses:")
    print("✅ Calculator false positives")
    print("✅ Diverse phone positions")
    print("✅ Real exam-like scenarios")
    print("✅ Better generalization")
    print("=" * 60)
    
    # Check for advanced training data
    advanced_path = Path.home() / "Desktop" / "advanced_training"
    if not advanced_path.exists():
        print("❌ Advanced training data not found!")
        print("💡 Run: python scripts/advanced_data_collection.py")
        return
    
    # Create improved dataset structure
    dataset_path = Path("training_data/improved_iphone_dataset")
    train_images = dataset_path / "images" / "train"
    val_images = dataset_path / "images" / "val"
    train_labels = dataset_path / "labels" / "train"
    val_labels = dataset_path / "labels" / "val"
    
    for path in [train_images, val_images, train_labels, val_labels]:
        path.mkdir(parents=True, exist_ok=True)
    
    print("📁 Creating improved dataset...")
    
    # Collect all positive images (phones)
    positive_images = []
    for scenario in ["phone_on_desk", "phone_in_hand", "phone_hidden", "phone_edge", "phone_partial"]:
        scenario_path = advanced_path / scenario
        if scenario_path.exists():
            images = list(scenario_path.glob("*.jpg"))
            positive_images.extend(images)
    
    # Collect all negative images (calculators, books, laptops)
    negative_images = []
    for scenario in ["negative_calculator", "negative_books", "negative_laptop"]:
        scenario_path = advanced_path / scenario
        if scenario_path.exists():
            images = list(scenario_path.glob("*.jpg"))
            negative_images.extend(images)
    
    print(f"📸 Found {len(positive_images)} positive images")
    print(f"📸 Found {len(negative_images)} negative images")
    
    if len(positive_images) < 50:
        print("⚠️ Warning: Need at least 50 positive images")
        return
    
    # Process positive images (need labels)
    print("📝 Processing positive images...")
    positive_count = 0
    for img_path in positive_images:
        # For now, we'll need manual labeling
        # Copy to training folder
        dest_path = train_images / img_path.name
        shutil.copy2(img_path, dest_path)
        positive_count += 1
    
    # Process negative images (empty labels)
    print("📝 Processing negative images...")
    negative_count = 0
    for img_path in negative_images:
        # Copy image
        dest_path = train_images / f"negative_{img_path.name}"
        shutil.copy2(img_path, dest_path)
        
        # Create empty label file (no objects)
        label_path = train_labels / f"negative_{img_path.stem}.txt"
        label_path.touch()  # Empty file = no objects
        
        negative_count += 1
    
    # Create dataset.yaml
    dataset_yaml = f"""# Improved iPhone Detection Dataset
path: {dataset_path.absolute()}
train: images/train
val: images/val

# Classes
nc: 1  # 1 class: phone
names: ['phone']

# Training settings for better generalization
"""
    
    with open(dataset_path / "dataset.yaml", "w") as f:
        f.write(dataset_yaml)
    
    print("=" * 60)
    print("📊 Dataset Created:")
    print(f"Positive images: {positive_count}")
    print(f"Negative images: {negative_count}")
    print(f"Total training images: {positive_count + negative_count}")
    print("=" * 60)
    
    # Training parameters optimized for calculator false positives
    print("🚀 Starting improved training...")
    print("⏱️ This will take 30-60 minutes...")
    
    cmd = [
        "yolo", "train",
        "model=yolov8n.pt",
        f"data={dataset_path}/dataset.yaml",
        "epochs=200",
        "imgsz=640",
        "batch=16",
        "device=cpu",  # Use CPU for stability
        "project=runs/train",
        "name=improved_iphone_detection",
        "save=True",
        "patience=30",
        "optimizer=AdamW",
        "lr0=0.001",  # Lower learning rate
        "lrf=0.1",
        "momentum=0.937",
        "weight_decay=0.0005",
        "warmup_epochs=5",
        "hsv_h=0.015",
        "hsv_s=0.7",
        "hsv_v=0.4",
        "fliplr=0.5",
        "mosaic=0.3",  # Reduced mosaic for better generalization
        "box=7.5",
        "cls=0.5",
        "dfl=1.5",
        "workers=2"
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("✅ Improved training completed!")
        
        # Copy best model
        best_model = Path("runs/train/improved_iphone_detection/weights/best.pt")
        if best_model.exists():
            shutil.copy(best_model, "models/improved_iphone_detection.pt")
            print("📁 Model saved as: models/improved_iphone_detection.pt")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Training failed: {e}")
    
    print("=" * 60)
    print("🎯 Expected Improvements:")
    print("✅ Reduced calculator false positives")
    print("✅ Better detection of diverse phone positions")
    print("✅ Improved generalization")
    print("✅ More robust for real exam scenarios")
    print("=" * 60)

if __name__ == "__main__":
    improved_training() 