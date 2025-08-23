# Simple Data Collection for YOLO Training
import cv2
import os
import time
from datetime import datetime

def simple_data_collection():
    """Simple data collection with camera feed always visible"""
    
    # Create directories
    phone_dir = "~/Desktop/simple_phones"
    calculator_dir = "~/Desktop/simple_calculators"
    os.makedirs(phone_dir, exist_ok=True)
    os.makedirs(calculator_dir, exist_ok=True)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    # Create named window and position it
    cv2.namedWindow('Camera Feed', cv2.WINDOW_NORMAL)
    cv2.moveWindow('Camera Feed', 100, 100)
    cv2.resizeWindow('Camera Feed', 640, 480)
    
    print("🚀 Simple Data Collection")
    print("=" * 40)
    print("📹 Camera window should be visible now!")
    print("=" * 40)
    
    # Show camera feed immediately
    print("📹 Showing camera feed...")
    for i in range(30):  # Show camera for 3 seconds
        ret, frame = cap.read()
        if ret:
            cv2.imshow('Camera Feed', frame)
            cv2.waitKey(100)  # 100ms delay
    
    print("✅ Camera feed is working!")
    print("\n🎯 Choose collection type:")
    print("1. 📱 Phone images")
    print("2. 🧮 Calculator images")
    print("3. 🚪 Exit")
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        print(f"\n📱 Starting PHONE collection...")
        print(f"📁 Saving to: {phone_dir}")
        print("📸 Press SPACEBAR to capture, Q to quit")
        
        image_count = 0
        while True:
            ret, frame = cap.read()
            if ret:
                cv2.imshow('Camera Feed', frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord(' '):  # Spacebar
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"phone_{timestamp}.jpg"
                    filepath = os.path.join(phone_dir, filename)
                    cv2.imwrite(filepath, frame)
                    image_count += 1
                    print(f"📸 Captured phone image {image_count}: {filename}")
        
        print(f"✅ Phone collection complete! Captured {image_count} images")
        
    elif choice == "2":
        print(f"\n🧮 Starting CALCULATOR collection...")
        print(f"📁 Saving to: {calculator_dir}")
        print("📸 Press SPACEBAR to capture, Q to quit")
        
        image_count = 0
        while True:
            ret, frame = cap.read()
            if ret:
                cv2.imshow('Camera Feed', frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord(' '):  # Spacebar
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"calculator_{timestamp}.jpg"
                    filepath = os.path.join(calculator_dir, filename)
                    cv2.imwrite(filepath, frame)
                    image_count += 1
                    print(f"📸 Captured calculator image {image_count}: {filename}")
        
        print(f"✅ Calculator collection complete! Captured {image_count} images")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n🎉 Data collection complete!")
    print("📊 Summary:")
    print(f"📱 Phone images: {len(os.listdir(phone_dir)) if os.path.exists(phone_dir) else 0}")
    print(f"🧮 Calculator images: {len(os.listdir(calculator_dir)) if os.path.exists(calculator_dir) else 0}")

if __name__ == "__main__":
    simple_data_collection() 