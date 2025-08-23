# Fast Data Collection for YOLO Training - Optimized for Performance
import cv2
import os
import time
from datetime import datetime

def fast_data_collection():
    """Fast data collection with minimal lag"""
    
    # Create directories
    phone_dir = "~/Desktop/fast_phones"
    calculator_dir = "~/Desktop/fast_calculators"
    os.makedirs(phone_dir, exist_ok=True)
    os.makedirs(calculator_dir, exist_ok=True)
    
    # Initialize camera with lower resolution for less lag
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    # Set camera properties for better performance
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    # Create smaller window for less processing
    cv2.namedWindow('Fast Camera', cv2.WINDOW_AUTOSIZE)
    cv2.moveWindow('Fast Camera', 100, 100)
    
    print("⚡ Fast Data Collection - Optimized for Performance")
    print("=" * 50)
    print("📹 Camera window should open quickly...")
    print("=" * 50)
    
    # Quick camera test (shorter duration)
    print("📹 Testing camera...")
    for i in range(10):  # Only 1 second test
        ret, frame = cap.read()
        if ret:
            # Resize frame for faster display
            frame_small = cv2.resize(frame, (480, 360))
            cv2.imshow('Fast Camera', frame_small)
            cv2.waitKey(100)
    
    print("✅ Camera ready!")
    print("\n🎯 Choose collection type:")
    print("1. 📱 Phone images")
    print("2. 🧮 Calculator images")
    print("3. 🚪 Exit")
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        print(f"\n📱 Starting FAST PHONE collection...")
        print(f"📁 Saving to: {phone_dir}")
        print("📸 Press SPACEBAR to capture, Q to quit")
        print("💡 Tip: Use smaller movements for better results")
        
        image_count = 0
        last_capture_time = 0
        
        while True:
            ret, frame = cap.read()
            if ret:
                # Resize for faster display
                frame_small = cv2.resize(frame, (480, 360))
                cv2.imshow('Fast Camera', frame_small)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord(' '):  # Spacebar
                    # Prevent rapid captures
                    current_time = time.time()
                    if current_time - last_capture_time > 0.5:  # 0.5 second cooldown
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                        filename = f"phone_{timestamp}.jpg"
                        filepath = os.path.join(phone_dir, filename)
                        cv2.imwrite(filepath, frame)  # Save full resolution
                        image_count += 1
                        print(f"📸 Phone {image_count}: {filename}")
                        last_capture_time = current_time
        
        print(f"✅ Phone collection complete! Captured {image_count} images")
        
    elif choice == "2":
        print(f"\n🧮 Starting FAST CALCULATOR collection...")
        print(f"📁 Saving to: {calculator_dir}")
        print("📸 Press SPACEBAR to capture, Q to quit")
        print("💡 Tip: Show different calculator angles")
        
        image_count = 0
        last_capture_time = 0
        
        while True:
            ret, frame = cap.read()
            if ret:
                # Resize for faster display
                frame_small = cv2.resize(frame, (480, 360))
                cv2.imshow('Fast Camera', frame_small)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord(' '):  # Spacebar
                    # Prevent rapid captures
                    current_time = time.time()
                    if current_time - last_capture_time > 0.5:  # 0.5 second cooldown
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                        filename = f"calculator_{timestamp}.jpg"
                        filepath = os.path.join(calculator_dir, filename)
                        cv2.imwrite(filepath, frame)  # Save full resolution
                        image_count += 1
                        print(f"📸 Calculator {image_count}: {filename}")
                        last_capture_time = current_time
        
        print(f"✅ Calculator collection complete! Captured {image_count} images")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n🎉 Fast data collection complete!")
    print("📊 Summary:")
    print(f"📱 Phone images: {len(os.listdir(phone_dir)) if os.path.exists(phone_dir) else 0}")
    print(f"🧮 Calculator images: {len(os.listdir(calculator_dir)) if os.path.exists(calculator_dir) else 0}")
    print("\n💡 Performance tips:")
    print("- Smaller window = less lag")
    print("- 0.5s cooldown prevents rapid captures")
    print("- Full resolution saved, small display")

if __name__ == "__main__":
    fast_data_collection() 