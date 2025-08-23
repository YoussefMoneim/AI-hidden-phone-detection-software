# Process Last Night's Images and Add to Combined Dataset
import os
import shutil
from pathlib import Path

def process_last_night_images():
    """Process images from last night's fast data collection"""
    
    print("🌙 Processing Last Night's Images...")
    print("=" * 50)
    
    # Paths to last night's images
    fast_phones_dir = "/Users/test_account/Desktop/Ai camera detection/~/Desktop/fast_phones"
    fast_calculators_dir = "/Users/test_account/Desktop/Ai camera detection/~/Desktop/fast_calculators"
    
    # Check if directories exist
    if not os.path.exists(fast_phones_dir):
        print("❌ Fast phones directory not found!")
        return
    
    if not os.path.exists(fast_calculators_dir):
        print("❌ Fast calculators directory not found!")
        return
    
    # Count images
    phone_images = [f for f in os.listdir(fast_phones_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    calculator_images = [f for f in os.listdir(fast_calculators_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    print(f"📱 Found {len(phone_images)} phone images")
    print(f"🧮 Found {len(calculator_images)} calculator images")
    
    if len(phone_images) == 0 and len(calculator_images) == 0:
        print("❌ No images found!")
        return
    
    # Create temporary directory for processing
    temp_dir = "~/Desktop/last_night_images"
    temp_phone_dir = os.path.expanduser(os.path.join(temp_dir, "phones"))
    temp_calc_dir = os.path.expanduser(os.path.join(temp_dir, "calculators"))
    
    os.makedirs(temp_phone_dir, exist_ok=True)
    os.makedirs(temp_calc_dir, exist_ok=True)
    
    # Copy phone images to temp directory
    print(f"\n📱 Copying phone images...")
    for i, img_name in enumerate(phone_images):
        src_path = os.path.join(fast_phones_dir, img_name)
        dest_name = f"last_night_phone_{i+1:03d}.jpg"
        dest_path = os.path.join(temp_phone_dir, dest_name)
        shutil.copy2(src_path, dest_path)
        print(f"   ✅ {img_name} → {dest_name}")
    
    # Copy calculator images to temp directory
    print(f"\n🧮 Copying calculator images...")
    for i, img_name in enumerate(calculator_images):
        src_path = os.path.join(fast_calculators_dir, img_name)
        dest_name = f"last_night_calculator_{i+1:03d}.jpg"
        dest_path = os.path.join(temp_calc_dir, dest_name)
        shutil.copy2(src_path, dest_path)
        print(f"   ✅ {img_name} → {dest_name}")
    
    print(f"\n✅ Images copied to temporary directory")
    print(f"📁 Phone images ready for labeling: {temp_phone_dir}")
    print(f"📁 Calculator images (negative): {temp_calc_dir}")
    
    # Instructions for next steps
    print(f"\n🎯 Next Steps:")
    print(f"1. Label the phone images:")
    print(f"   python scripts/advanced_labeling.py")
    print(f"2. Add to combined dataset:")
    print(f"   python scripts/add_to_combined_dataset.py")
    print(f"3. Calculator images are negative (no labels needed)")
    
    return temp_phone_dir, temp_calc_dir

if __name__ == "__main__":
    process_last_night_images() 