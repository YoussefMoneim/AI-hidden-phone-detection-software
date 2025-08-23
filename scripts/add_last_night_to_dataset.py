# Add Last Night Images to Combined Dataset
import os
import shutil
from pathlib import Path

def add_last_night_to_dataset():
    """Add last night's labeled images to the combined dataset"""
    
    print("🔄 Adding Last Night Images to Combined Dataset...")
    print("=" * 60)
    
    # Paths
    last_night_images = Path.home() / "Desktop" / "last_night_images" / "phones"
    last_night_labels = Path.home() / "Desktop" / "last_night_labels"
    combined_dataset = Path.home() / "Desktop" / "combined_dataset"
    
    # Check if directories exist
    if not last_night_images.exists():
        print("❌ Last night images directory not found!")
        return
    
    if not last_night_labels.exists():
        print("❌ Last night labels directory not found!")
        return
    
    if not combined_dataset.exists():
        print("❌ Combined dataset directory not found!")
        return
    
    # Count current dataset
    current_train_images = len(list((combined_dataset / "images" / "train").glob("*.jpg")))
    current_val_images = len(list((combined_dataset / "images" / "val").glob("*.jpg")))
    
    print(f"📊 Current dataset: {current_train_images} train, {current_val_images} val")
    
    # Get last night images and labels
    last_night_image_files = list(last_night_images.glob("*.jpg"))
    last_night_label_files = list(last_night_labels.glob("*.txt"))
    
    print(f"📱 Last night images: {len(last_night_image_files)}")
    print(f"🏷️  Last night labels: {len(last_night_label_files)}")
    
    # Verify all images have labels
    image_stems = {img.stem for img in last_night_image_files}
    label_stems = {label.stem for label in last_night_label_files}
    
    missing_labels = image_stems - label_stems
    if missing_labels:
        print(f"⚠️  Warning: {len(missing_labels)} images missing labels")
        print(f"   Missing: {list(missing_labels)[:5]}...")
    
    # Split into train/val (80/20)
    import random
    random.seed(42)  # For reproducible splits
    
    all_pairs = []
    for img_file in last_night_image_files:
        label_file = last_night_labels / f"{img_file.stem}.txt"
        if label_file.exists():
            all_pairs.append((img_file, label_file))
    
    random.shuffle(all_pairs)
    
    split_idx = int(len(all_pairs) * 0.8)
    train_pairs = all_pairs[:split_idx]
    val_pairs = all_pairs[split_idx:]
    
    print(f"📈 Split: {len(train_pairs)} train, {len(val_pairs)} val")
    
    # Copy to combined dataset
    train_images_dir = combined_dataset / "images" / "train"
    train_labels_dir = combined_dataset / "labels" / "train"
    val_images_dir = combined_dataset / "images" / "val"
    val_labels_dir = combined_dataset / "labels" / "val"
    
    # Copy train files
    print(f"\n📁 Copying train files...")
    for img_file, label_file in train_pairs:
        # Copy image
        dest_img = train_images_dir / f"last_night_{img_file.name}"
        shutil.copy2(img_file, dest_img)
        
        # Copy label
        dest_label = train_labels_dir / f"last_night_{label_file.name}"
        shutil.copy2(label_file, dest_label)
    
    # Copy val files
    print(f"📁 Copying validation files...")
    for img_file, label_file in val_pairs:
        # Copy image
        dest_img = val_images_dir / f"last_night_{img_file.name}"
        shutil.copy2(img_file, dest_img)
        
        # Copy label
        dest_label = val_labels_dir / f"last_night_{label_file.name}"
        shutil.copy2(label_file, dest_label)
    
    # Count final dataset
    final_train_images = len(list(train_images_dir.glob("*.jpg")))
    final_val_images = len(list(val_images_dir.glob("*.jpg")))
    
    print(f"\n✅ Successfully added last night images!")
    print(f"📊 Final dataset: {final_train_images} train, {final_val_images} val")
    print(f"📈 Added: {len(train_pairs) + len(val_pairs)} new images")
    
    # Count positive vs negative
    train_positives = 0
    train_negatives = 0
    val_positives = 0
    val_negatives = 0
    
    for label_file in train_labels_dir.glob("*.txt"):
        with open(label_file, 'r') as f:
            content = f.read().strip()
            if content:
                train_positives += 1
            else:
                train_negatives += 1
    
    for label_file in val_labels_dir.glob("*.txt"):
        with open(label_file, 'r') as f:
            content = f.read().strip()
            if content:
                val_positives += 1
            else:
                val_negatives += 1
    
    print(f"\n📊 Dataset Composition:")
    print(f"   Train: {train_positives} positive, {train_negatives} negative")
    print(f"   Val: {val_positives} positive, {val_negatives} negative")
    print(f"   Total: {train_positives + val_positives} positive, {train_negatives + val_negatives} negative")
    
    print(f"\n🎯 Ready for training!")
    print(f"💡 Run: python scripts/improved_kaggle_training.py")

if __name__ == "__main__":
    add_last_night_to_dataset() 