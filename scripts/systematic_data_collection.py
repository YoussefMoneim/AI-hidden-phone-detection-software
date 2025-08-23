# Systematic Data Collection for YOLO Training
# Based on official YOLO best practices

import cv2
import os
import time
import threading
from datetime import datetime

def systematic_data_collection():
    """Systematic data collection with optimal variations"""
    
    # Create directories
    phone_dir = "~/Desktop/systematic_phones"
    calculator_dir = "~/Desktop/systematic_calculators"
    os.makedirs(phone_dir, exist_ok=True)
    os.makedirs(calculator_dir, exist_ok=True)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    # Create named window and position it
    cv2.namedWindow('Camera Feed - Press Q to quit', cv2.WINDOW_NORMAL)
    cv2.moveWindow('Camera Feed - Press Q to quit', 100, 100)
    cv2.resizeWindow('Camera Feed - Press Q to quit', 640, 480)
    
    print("🚀 Systematic Data Collection - YOLO Best Practices")
    print("=" * 60)
    print("📚 Based on official YOLO documentation")
    print("=" * 60)
    
    # Flag to control camera display
    show_camera = True
    
    # Function to continuously show camera feed
    def show_camera_feed():
        while show_camera:
            ret, frame = cap.read()
            if ret:
                cv2.imshow('Camera Feed - Press Q to quit', frame)
                cv2.waitKey(1)
            time.sleep(0.03)  # ~30 FPS
    
    # Start camera display thread
    camera_thread = threading.Thread(target=show_camera_feed, daemon=True)
    camera_thread.start()
    
    # Collection patterns
    phone_variations = [
        "Center position",
        "Slightly up (2-3 inches)",
        "Slightly down (2-3 inches)", 
        "Slightly left (2-3 inches)",
        "Slightly right (2-3 inches)",
        "Slight rotation left (5-10°)",
        "Slight rotation right (5-10°)",
        "Slightly closer",
        "Slightly farther",
        "Slight tilt forward",
        "Slight tilt backward"
    ]
    
    calculator_variations = [
        "Center position",
        "Slightly up (2-3 inches)",
        "Slightly down (2-3 inches)",
        "Slightly left (2-3 inches)", 
        "Slightly right (2-3 inches)",
        "Rotation 90° clockwise",
        "Rotation 90° counter-clockwise",
        "Slight tilt left",
        "Slight tilt right",
        "Different calculator model (if available)"
    ]
    
    def capture_with_guidance(image_type, variations):
        """Capture images with systematic guidance"""
        image_count = 0
        
        for i, variation in enumerate(variations):
            print(f"\n📸 {image_type.upper()} - Variation {i+1}/{len(variations)}")
            print(f"🎯 Position: {variation}")
            print("⏰ Get ready... 3 seconds to position...")
            
            # Countdown
            for count in range(3, 0, -1):
                print(f"   {count}...")
                time.sleep(1)
            
            print("📸 CAPTURING NOW!")
            print("💡 Taking 5 shots with natural variations...")
            
            # Capture multiple images for this variation with natural changes
            for j in range(5):  # 5 images per variation
                ret, frame = cap.read()
                if ret:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"{image_type}_var{i+1:02d}_shot{j+1}_{timestamp}.jpg"
                    
                    if image_type == "phone":
                        filepath = os.path.join(phone_dir, filename)
                    else:
                        filepath = os.path.join(calculator_dir, filename)
                    
                    cv2.imwrite(filepath, frame)
                    image_count += 1
                    print(f"   ✅ Shot {j+1}/5: {filename}")
                    
                    # Natural variations between shots
                    if j < 4:  # Not the last shot
                        print("   🔄 Natural variation (breathing, focus, lighting)...")
                        time.sleep(1.5)  # Allow for natural changes
            
            print(f"✅ Completed variation {i+1}: {variation} (5 shots)")
            
            if i < len(variations) - 1:
                print("⏸️  Press any key to continue to next variation...")
                input()  # Wait for user input
        
        return image_count
    
    # Main collection loop
    while True:
        print("\n" + "="*60)
        print("🎯 Choose collection type:")
        print("1. 📱 Phone variations (positive images)")
        print("2. 🧮 Calculator variations (negative images)")
        print("3. 🚪 Exit")
        print("="*60)
        
        choice = input("Enter choice (1-3): ").strip()
        
        if choice == "1":
            print(f"\n📱 Starting PHONE collection...")
            print(f"📁 Saving to: {phone_dir}")
            phone_count = capture_with_guidance("phone", phone_variations)
            print(f"✅ Phone collection complete! Captured {phone_count} images")
            
        elif choice == "2":
            print(f"\n🧮 Starting CALCULATOR collection...")
            print(f"📁 Saving to: {calculator_dir}")
            calculator_count = capture_with_guidance("calculator", calculator_variations)
            print(f"✅ Calculator collection complete! Captured {calculator_count} images")
            
        elif choice == "3":
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")
    
    # Stop camera display
    show_camera = False
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n🎉 Systematic data collection complete!")
    print("📊 Summary:")
    print(f"📱 Phone images: {len(os.listdir(phone_dir)) if os.path.exists(phone_dir) else 0}")
    print(f"🧮 Calculator images: {len(os.listdir(calculator_dir)) if os.path.exists(calculator_dir) else 0}")
    print("\n💡 Tips for best results:")
    print("- Keep same background and lighting")
    print("- Make small, systematic movements")
    print("- Use consistent positioning")
    print("- Avoid dramatic changes between shots")

if __name__ == "__main__":
    systematic_data_collection() 