# Process New Images and Add to Combined Dataset
import os
import shutil
from pathlib import Path

def process_new_images():
    """Process new images from fast data collection and add to combined dataset"""
    
    print("🔄 Processing New Images...")
    print("=" * 50)
    
    # Check for new image directories
    phone_dirs = [
        "~/Desktop/fast_phones",
        "~/Desktop/simple_phones", 
        "~/Desktop/systematic_phones"
    ]
    
    calculator_dirs = [
        "~/Desktop/fast_calculators",
        "~/Desktop/simple_calculators",
        "~/Desktop/systematic_calculators"
    ]
    
    # Find which directories exist and have images
    phone_images = []
    calculator_images = []
    
    for phone_dir in phone_dirs:
        expanded_dir = os.path.expanduser(phone_dir)
        if os.path.exists(expanded_dir):
            images = [f for f in os.listdir(expanded_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if images:
                print(f"📱 Found {len(images)} phone images in {phone_dir}")
                for img in images:
                    phone_images.append(os.path.join(expanded_dir, img))
    
    for calc_dir in calculator_dirs:
        expanded_dir = os.path.expanduser(calc_dir)
        if os.path.exists(expanded_dir):
            images = [f for f in os.listdir(expanded_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if images:
                print(f"🧮 Found {len(images)} calculator images in {calc_dir}")
                for img in images:
                    calculator_images.append(os.path.join(expanded_dir, img))
    
    if not phone_images and not calculator_images:
        print("❌ No new images found!")
        print("💡 Make sure you've captured some images first")
        return
    
    print(f"\n📊 Summary:")
    print(f"📱 Phone images: {len(phone_images)}")
    print(f"🧮 Calculator images: {len(calculator_images)}")
    
    # Create temporary directory for processing
    temp_dir = "~/Desktop/temp_new_images"
    temp_phone_dir = os.path.join(temp_dir, "phones")
    temp_calc_dir = os.path.join(temp_dir, "calculators")
    
    os.makedirs(temp_phone_dir, exist_ok=True)
    os.makedirs(temp_calc_dir, exist_ok=True)
    
    # Copy phone images to temp directory
    for i, img_path in enumerate(phone_images):
        filename = f"new_phone_{i+1:03d}.jpg"
        dest_path = os.path.join(temp_phone_dir, filename)
        shutil.copy2(img_path, dest_path)
        print(f"📱 Copied: {os.path.basename(img_path)} → {filename}")
    
    # Copy calculator images to temp directory  
    for i, img_path in enumerate(calculator_images):
        filename = f"new_calculator_{i+1:03d}.jpg"
        dest_path = os.path.join(temp_calc_dir, filename)
        shutil.copy2(img_path, dest_path)
        print(f"🧮 Copied: {os.path.basename(img_path)} → {filename}")
    
    print(f"\n✅ Images copied to temporary directory")
    print(f"📁 Phone images ready for labeling: {temp_phone_dir}")
    print(f"📁 Calculator images (negative): {temp_calc_dir}")
    
    # Instructions for labeling
    print(f"\n🎯 Next Steps:")
    print(f"1. Run labeling script for phone images:")
    print(f"   python scripts/advanced_labeling.py")
    print(f"2. Calculator images are negative (no labels needed)")
    print(f"3. Run script to add to combined dataset")
    
    return temp_phone_dir, temp_calc_dir

if __name__ == "__main__":
    process_new_images() 