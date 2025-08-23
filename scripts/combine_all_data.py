#!/usr/bin/env python3
"""
Combine All Data for Retraining
Combines all positive and negative images into one organized dataset
"""
import os
import shutil
from pathlib import Path

def combine_all_data():
    print("🔄 Combining All Data for Retraining")
    print("=" * 50)
    
    # Define source paths
    advanced_path = Path.home() / "Desktop" / "advanced_training"
    negative_path = Path.home() / "Desktop" / "iphone_training" / "negative_images"
    smart_negative_path = Path.home() / "Desktop" / "iphone_training" / "smart_negatives"
    labels_dir = Path.home() / "Desktop" / "phone_labels"
    
    # Define destination path
    combined_path = Path.home() / "Desktop" / "combined_dataset"
    combined_images = combined_path / "images"
    combined_labels = combined_path / "labels"
    
    # Create destination directories
    combined_images.mkdir(parents=True, exist_ok=True)
    combined_labels.mkdir(parents=True, exist_ok=True)
    
    print("📁 Creating combined dataset structure...")
    
    # Copy all positive images and their labels
    positive_folders = ["phone_on_desk", "phone_in_hand", "phone_hidden", "phone_edge", "phone_partial"]
    positive_count = 0
    
    print("\n📸 Copying positive images...")
    for folder in positive_folders:
        folder_path = advanced_path / folder
        if folder_path.exists():
            images = list(folder_path.glob("*.jpg"))
            for img_path in images:
                # Copy image
                shutil.copy2(img_path, combined_images / img_path.name)
                
                # Copy label if it exists
                label_path = labels_dir / f"{img_path.stem}.txt"
                if label_path.exists():
                    shutil.copy2(label_path, combined_labels / f"{img_path.stem}.txt")
                else:
                    # Create empty label for unlabeled images
                    empty_label = combined_labels / f"{img_path.stem}.txt"
                    empty_label.touch()
                
                positive_count += 1
    
    print(f"✅ Copied {positive_count} positive images")
    
    # Copy negative images with empty labels
    negative_count = 0
    
    print("\n❌ Copying negative images...")
    
    # Copy from negative_images folder
    if negative_path.exists():
        negative_images = list(negative_path.glob("*.jpg"))
        for img_path in negative_images:
            shutil.copy2(img_path, combined_images / img_path.name)
            # Create empty label
            empty_label = combined_labels / f"{img_path.stem}.txt"
            empty_label.touch()
            negative_count += len(negative_images)
    
    # Copy from smart_negatives folder
    if smart_negative_path.exists():
        smart_negatives = list(smart_negative_path.glob("*.jpg"))
        for img_path in smart_negatives:
            shutil.copy2(img_path, combined_images / img_path.name)
            # Create empty label
            empty_label = combined_labels / f"{img_path.stem}.txt"
            empty_label.touch()
            negative_count += len(smart_negatives)
    
    print(f"✅ Copied {negative_count} negative images")
    
    # Count total images
    total_images = len(list(combined_images.glob("*.jpg")))
    total_labels = len(list(combined_labels.glob("*.txt")))
    
    print(f"\n📊 Combined Dataset Summary:")
    print(f"📁 Location: {combined_path}")
    print(f"📸 Total images: {total_images}")
    print(f"📝 Total labels: {total_labels}")
    print(f"✅ Positive images: {positive_count}")
    print(f"❌ Negative images: {negative_count}")
    print(f"📊 Positive ratio: {positive_count/total_images*100:.1f}%")
    print(f"📊 Negative ratio: {negative_count/total_images*100:.1f}%")
    
    # Create dataset.yaml for training
    dataset_yaml = combined_path / "dataset.yaml"
    with open(dataset_yaml, 'w') as f:
        f.write(f"""# YOLOv8 Dataset Configuration
path: {combined_path}  # dataset root dir
train: images  # train images (relative to 'path')
val: images  # val images (relative to 'path')

# Classes
nc: 1  # number of classes
names: ['phone']  # class names
""")
    
    print(f"\n📄 Created dataset.yaml: {dataset_yaml}")
    
    print("\n🎉 Dataset combination complete!")
    print("🚀 Ready for retraining with all your data!")
    print("\n💡 Next steps:")
    print("1. Review the combined dataset")
    print("2. Upload to Kaggle for retraining")
    print("3. Expect even better results!")

if __name__ == "__main__":
    combine_all_data() 