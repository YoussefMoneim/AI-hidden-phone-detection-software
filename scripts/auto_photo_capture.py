#!/usr/bin/env python3
"""
Automatic Photo Capture for iPhone Training
Takes photos every second automatically
"""

import cv2
import os
import sys
from pathlib import Path
import time
from datetime import datetime
import threading

def auto_capture():
    """Automatic photo capture every second"""
    
    print("📸 Automatic iPhone Photo Capture")
    print("=" * 50)
    print("Instructions:")
    print("1. Hold your iPhone in different positions")
    print("2. Photos taken automatically every second")
    print("3. Press 'q' to quit")
    print("4. Photos saved to Desktop/iphone_training/auto_capture/")
    print("=" * 50)
    
    # Create desktop directory with subfolder
    desktop_path = Path.home() / "Desktop" / "iphone_training" / "auto_capture"
    desktop_path.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 Photos will be saved to: {desktop_path}")
    print("=" * 50)
    
    # Start camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open camera")
        return
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    print("✅ Camera started - Auto capture ready!")
    print("🎯 Hold iPhone in different positions - photos taken every second")
    print("=" * 50)
    
    photo_count = 0
    last_capture_time = 0
    capture_interval = 1.0  # 1 second interval
    running = True
    
    def capture_photo():
        """Capture photo function"""
        nonlocal photo_count, last_capture_time
        
        while running:
            current_time = time.time()
            if current_time - last_capture_time >= capture_interval:
                ret, frame = cap.read()
                if ret:
                    # Capture photo
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"auto_iphone_{timestamp}.jpg"
                    filepath = desktop_path / filename
                    
                    # Save photo
                    cv2.imwrite(str(filepath), frame)
                    photo_count += 1
                    last_capture_time = current_time
                    
                    print(f"📸 Auto captured: {filename} ({photo_count} total)")
                
                time.sleep(0.1)  # Small delay to prevent excessive CPU usage
    
    # Start capture thread
    capture_thread = threading.Thread(target=capture_photo)
    capture_thread.daemon = True
    capture_thread.start()
    
    # Main display loop
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add instructions overlay
        cv2.putText(frame, "AUTO CAPTURE - Hold iPhone in different positions", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Photos captured: {photo_count}", (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Photos taken every 1 second automatically", (10, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, "Press 'q' to quit", (10, 120), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Add countdown indicator
        time_since_last = time.time() - last_capture_time
        if time_since_last < capture_interval:
            countdown = capture_interval - time_since_last
            cv2.putText(frame, f"Next capture in: {countdown:.1f}s", (10, 150), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Show frame
        cv2.imshow('Automatic iPhone Capture - Every 1 Second', frame)
        
        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
    
    # Cleanup
    running = False
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n" + "=" * 50)
    print("🎉 Auto Photo Capture Complete!")
    print("=" * 50)
    print(f"📸 Total photos captured: {photo_count}")
    print(f"📁 Location: {desktop_path}")
    print("\n📋 Next steps:")
    print("1. Review photos in Desktop/iphone_training/auto_capture/")
    print("2. Delete blurry/bad photos")
    print("3. Move good photos to training folder")
    print("4. Create labels using makesense.ai")
    print("5. Run training script")
    print("=" * 50)

if __name__ == "__main__":
    auto_capture() 