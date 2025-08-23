# ============================================================
# 🚀 YOLO 11s Training on Kaggle - Enhanced Accuracy
# ============================================================
# This code trains a YOLO 11s model on your phone detection dataset
# for maximum accuracy in academic integrity applications

# Install required packages
!pip install ultralytics
!pip install torch torchvision

# Import libraries
import os
from pathlib import Path
import yaml

# ============================================================
# 📁 Dataset Setup
# ============================================================

# Set dataset path (Kaggle automatically extracts datasets)
dataset_path = Path('/kaggle/input/dataset2/kaggle_phone_dataset')

# Verify dataset exists
if not dataset_path.exists():
    print("❌ Dataset not found!")
    print("Common Kaggle paths to check:")
    print("- /kaggle/input/dataset2/kaggle_phone_dataset")
    print("- /kaggle/input/phone-detection-dataset/kaggle_phone_dataset")
    print("- /kaggle/input/your-dataset-name/")
    raise FileNotFoundError(f"Dataset not found at {dataset_path}")

print(f"✅ Dataset found at: {dataset_path}")

# ============================================================
# 🔧 Create dataset.yaml for Kaggle
# ============================================================

# Create dataset.yaml with relative paths for Kaggle
dataset_yaml_content = f"""
# YOLO Dataset Configuration for Phone Detection
path: {dataset_path}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val      # val images (relative to 'path')

# Classes
nc: 1  # number of classes
names: ['phone']  # class names
"""

# Save dataset.yaml in Kaggle working directory
with open('/kaggle/working/dataset.yaml', 'w') as f:
    f.write(dataset_yaml_content)

print("✅ Created dataset.yaml with relative paths")

# ============================================================
# 🎯 Training Configuration - YOLO 11s
# ============================================================

from ultralytics import YOLO

# Load YOLO 11s model (smaller than 11n but better than 8n)
model = YOLO('yolo11s.pt')

# Simplified training configuration for YOLO 11s (only valid parameters)
training_config = {
    'data': '/kaggle/working/dataset.yaml',
    'epochs': 150,  # More epochs for better convergence
    'batch': 16,    # Optimal batch size for 11s
    'imgsz': 640,   # Standard image size
    'patience': 30, # Early stopping patience
    'optimizer': 'AdamW',  # Best optimizer for 11s
    'lr0': 0.001,   # Initial learning rate
    'lrf': 0.01,    # Final learning rate factor
    'momentum': 0.937,
    'weight_decay': 0.0005,
    'warmup_epochs': 3,
    'warmup_momentum': 0.8,
    'warmup_bias_lr': 0.1,
    'box': 7.5,     # Box loss gain
    'cls': 0.5,     # Class loss gain
    'dfl': 1.5,     # DFL loss gain
    'pose': 12.0,   # Pose loss gain
    'kobj': 2.0,    # Keypoint obj loss gain
    'label_smoothing': 0.0,  # Label smoothing epsilon
    'nbs': 64,      # Nominal batch size
    'overlap_mask': True,
    'mask_ratio': 4,
    'dropout': 0.0, # Use dropout 0.0 to disable
    'val': True,
    'plots': True,
    'save': True,
    'save_period': 10,
    'cache': False,
    'device': 0,    # GPU device
    'workers': 8,   # Number of worker threads
    'project': 'phone_detection',
    'name': 'yolo11s_model_v1',
    'exist_ok': True,
    'pretrained': True,
    'verbose': True,
    'seed': 42,
    'deterministic': True,
    'single_cls': True,  # Single class (phone only)
    'rect': False,
    'cos_lr': True,
    'close_mosaic': 10,
    'resume': False,
    'amp': True,    # Automatic Mixed Precision
    'fraction': 1.0,
    'profile': False,
    'freeze': None,
    'multi_scale': False
}

print("🔥 Starting YOLO 11s Training...")
print("=" * 60)

# ============================================================
# 🚀 Start Training
# ============================================================

# Start training with YOLO 11s (only valid parameters)
results = model.train(
    data=training_config['data'],
    epochs=training_config['epochs'],
    batch=training_config['batch'],
    imgsz=training_config['imgsz'],
    patience=training_config['patience'],
    optimizer=training_config['optimizer'],
    lr0=training_config['lr0'],
    lrf=training_config['lrf'],
    momentum=training_config['momentum'],
    weight_decay=training_config['weight_decay'],
    warmup_epochs=training_config['warmup_epochs'],
    warmup_momentum=training_config['warmup_momentum'],
    warmup_bias_lr=training_config['warmup_bias_lr'],
    box=training_config['box'],
    cls=training_config['cls'],
    dfl=training_config['dfl'],
    pose=training_config['pose'],
    kobj=training_config['kobj'],
    nbs=training_config['nbs'],
    overlap_mask=training_config['overlap_mask'],
    mask_ratio=training_config['mask_ratio'],
    dropout=training_config['dropout'],
    val=training_config['val'],
    plots=training_config['plots'],
    save=training_config['save'],
    save_period=training_config['save_period'],
    cache=training_config['cache'],
    device=training_config['device'],
    workers=training_config['workers'],
    project=training_config['project'],
    name=training_config['name'],
    exist_ok=training_config['exist_ok'],
    pretrained=training_config['pretrained'],
    verbose=training_config['verbose'],
    seed=training_config['seed'],
    deterministic=training_config['deterministic'],
    single_cls=training_config['single_cls'],
    rect=training_config['rect'],
    cos_lr=training_config['cos_lr'],
    close_mosaic=training_config['close_mosaic'],
    resume=training_config['resume'],
    amp=training_config['amp'],
    fraction=training_config['fraction'],
    profile=training_config['profile'],
    freeze=training_config['freeze'],
    multi_scale=training_config['multi_scale']
)

print("✅ Training completed!")

# ============================================================
# 📊 Evaluate Results
# ============================================================

print("📊 Evaluating Results...")
print("=" * 60)

# Evaluate the best model
best_model_path = f"/kaggle/working/{training_config['project']}/{training_config['name']}/weights/best.pt"
model = YOLO(best_model_path)

# Run validation
metrics = model.val()

print(f"📈 mAP50: {metrics.box.map50:.4f}")
print(f"📈 mAP50-95: {metrics.box.map:.4f}")
print(f"📈 Precision: {metrics.box.mp:.4f}")
print(f"📈 Recall: {metrics.box.mr:.4f}")

# ============================================================
# 🧪 Test on Sample Images
# ============================================================

print("🧪 Testing on Sample Images...")
print("=" * 60)

# Test on a few validation images
val_images = list(dataset_path.glob('images/val/*.jpg'))[:5]

for img_path in val_images:
    print(f"Testing: {img_path.name}")
    results = model.predict(str(img_path), conf=0.3, verbose=False)
    
    for result in results:
        if result.boxes is not None and len(result.boxes) > 0:
            confidences = result.boxes.conf.cpu().numpy()
            print(f"  Detected {len(result.boxes)} phones")
            print(f"  Confidence: {confidences[0]:.3f}")
        else:
            print(f"  No phones detected")

# ============================================================
# 💾 Prepare Model for Download
# ============================================================

print("💾 Preparing Model for Download...")
print("=" * 60)

import shutil

# Copy best model to working directory for easy download
best_model_source = f"/kaggle/working/{training_config['project']}/{training_config['name']}/weights/best.pt"
best_model_dest = "/kaggle/working/phone_detection_yolo11s_best.pt"

if os.path.exists(best_model_source):
    shutil.copy2(best_model_source, best_model_dest)
    print(f"✅ Model saved as: {best_model_dest}")
else:
    print(f"❌ Best model not found at: {best_model_source}")

# Save training summary
summary_content = f"""
YOLO 11s Phone Detection Training Summary
=========================================

Model: YOLO 11s (Enhanced Accuracy)
Dataset: {len(list(dataset_path.glob('images/train/*.jpg')))} training, {len(list(dataset_path.glob('images/val/*.jpg')))} validation
Epochs: {training_config['epochs']}
Batch Size: {training_config['batch']}
Image Size: {training_config['imgsz']}
Optimizer: {training_config['optimizer']}
Learning Rate: {training_config['lr0']}

Results:
- mAP50: {metrics.box.map50:.4f}
- mAP50-95: {metrics.box.map:.4f}
- Precision: {metrics.box.mp:.4f}
- Recall: {metrics.box.mr:.4f}

Model saved as: phone_detection_yolo11s_best.pt
"""

with open("/kaggle/working/training_summary_yolo11s.txt", "w") as f:
    f.write(summary_content)

print("✅ Summary saved as: /kaggle/working/training_summary_yolo11s.txt")
print("🎉 Training Complete!")
print("📥 Download the model file from the output section")
print("💡 Use the model in your local detection system") 