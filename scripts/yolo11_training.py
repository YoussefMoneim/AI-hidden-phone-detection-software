#!/usr/bin/env python3
"""
YOLO 11 Training for iPhone Detection
Advanced training with the latest YOLO architecture
"""
import os
import shutil
from pathlib import Path
import subprocess
import sys

def yolo11_training():
    print("🚀 YOLO 11 Advanced Training")
    print("=" * 60)
    print("Using the latest YOLO architecture for maximum performance")
    print("⚠️ Requires more data and computational resources")
    print("=" * 60)
    
    # Install YOLO 11
    print("📦 Installing YOLO 11...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "ultralytics"], check=True)
        print("✅ YOLO 11 installed")
    except:
        print("❌ Failed to install YOLO 11")
        return
    
    # Check for training data
    advanced_path = Path.home() / "Desktop" / "advanced_training"
    if not advanced_path.exists():
        print("❌ Advanced training data not found!")
        print("💡 Run: python scripts/advanced_data_collection.py")
        return
    
    # Create YOLO 11 dataset
    dataset_path = Path("training_data/yolo11_iphone_dataset")
    train_images = dataset_path / "images" / "train"
    val_images = dataset_path / "images" / "val"
    train_labels = dataset_path / "labels" / "train"
    val_labels = dataset_path / "labels" / "val"
    
    for path in [train_images, val_images, train_labels, val_labels]:
        path.mkdir(parents=True, exist_ok=True)
    
    print("📁 Creating YOLO 11 dataset...")
    
    # Collect images (same as before)
    positive_images = []
    for scenario in ["phone_on_desk", "phone_in_hand", "phone_hidden", "phone_edge", "phone_partial"]:
        scenario_path = advanced_path / scenario
        if scenario_path.exists():
            images = list(scenario_path.glob("*.jpg"))
            positive_images.extend(images)
    
    negative_images = []
    for scenario in ["negative_calculator", "negative_books", "negative_laptop"]:
        scenario_path = advanced_path / scenario
        if scenario_path.exists():
            images = list(scenario_path.glob("*.jpg"))
            negative_images.extend(images)
    
    print(f"📸 Found {len(positive_images)} positive images")
    print(f"📸 Found {len(negative_images)} negative images")
    
    if len(positive_images) < 100:  # YOLO 11 needs more data
        print("⚠️ Warning: YOLO 11 needs at least 100 positive images")
        print("💡 Consider collecting more data first")
        return
    
    # Process images
    print("📝 Processing images...")
    positive_count = 0
    for img_path in positive_images:
        dest_path = train_images / img_path.name
        shutil.copy2(img_path, dest_path)
        positive_count += 1
    
    negative_count = 0
    for img_path in negative_images:
        dest_path = train_images / f"negative_{img_path.name}"
        shutil.copy2(img_path, dest_path)
        label_path = train_labels / f"negative_{img_path.stem}.txt"
        label_path.touch()
        negative_count += 1
    
    # Create dataset.yaml
    dataset_yaml = f"""# YOLO 11 iPhone Detection Dataset
path: {dataset_path.absolute()}
train: images/train
val: images/val

# Classes
nc: 1  # 1 class: phone
names: ['phone']

# YOLO 11 specific settings
"""
    
    with open(dataset_path / "dataset.yaml", "w") as f:
        f.write(dataset_yaml)
    
    print("=" * 60)
    print("📊 YOLO 11 Dataset Created:")
    print(f"Positive images: {positive_count}")
    print(f"Negative images: {negative_count}")
    print(f"Total training images: {positive_count + negative_count}")
    print("=" * 60)
    
    # YOLO 11 training parameters
    print("🚀 Starting YOLO 11 training...")
    print("⏱️ This will take 1-2 hours...")
    print("💡 YOLO 11 requires more computational resources")
    
    cmd = [
        "yolo", "train",
        "model=yolo11n.pt",  # YOLO 11 nano model
        f"data={dataset_path}/dataset.yaml",
        "epochs=300",  # More epochs for YOLO 11
        "imgsz=640",
        "batch=8",  # Smaller batch for stability
        "device=cpu",  # Use CPU for stability
        "project=runs/train",
        "name=yolo11_iphone_detection",
        "save=True",
        "patience=50",
        "optimizer=AdamW",
        "lr0=0.0005",  # Lower learning rate for YOLO 11
        "lrf=0.1",
        "momentum=0.937",
        "weight_decay=0.0005",
        "warmup_epochs=10",
        "hsv_h=0.015",
        "hsv_s=0.7",
        "hsv_v=0.4",
        "fliplr=0.5",
        "mosaic=0.5",
        "box=7.5",
        "cls=0.5",
        "dfl=1.5",
        "workers=2"
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("✅ YOLO 11 training completed!")
        
        # Copy best model
        best_model = Path("runs/train/yolo11_iphone_detection/weights/best.pt")
        if best_model.exists():
            shutil.copy(best_model, "models/yolo11_iphone_detection.pt")
            print("📁 Model saved as: models/yolo11_iphone_detection.pt")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ YOLO 11 training failed: {e}")
        print("💡 This might be due to insufficient data or resources")
    
    print("=" * 60)
    print("🎯 YOLO 11 Expected Benefits:")
    print("✅ Potentially higher accuracy")
    print("✅ Better feature learning")
    print("✅ More advanced architecture")
    print("✅ Future-proof model")
    print("=" * 60)

if __name__ == "__main__":
    yolo11_training() 