#!/usr/bin/env python3
"""
Negative Image Capture for iPhone Training
Captures images of objects that should NOT be detected as phones
"""

import cv2
import os
import sys
from pathlib import Path
import time
from datetime import datetime
import threading

def negative_capture():
    """Capture negative images (non-phone objects)"""
    
    print("📸 Negative Image Capture for Training")
    print("=" * 50)
    print("This captures images of objects that should NOT be phones:")
    print("✅ Calculators (scientific, basic)")
    print("✅ Books, notebooks, papers")
    print("✅ Pens, pencils, highlighters")
    print("✅ Laptops, tablets (different from phones)")
    print("✅ Watches, jewelry")
    print("✅ Empty desks, backgrounds")
    print("=" * 50)
    print("Instructions:")
    print("1. Show different objects that are NOT phones")
    print("2. Photos taken automatically every 2 seconds")
    print("3. Press 'q' to quit")
    print("4. Photos saved to Desktop/iphone_training/negative_images/")
    print("=" * 50)
    
    # Create desktop directory for negative images
    desktop_path = Path.home() / "Desktop" / "iphone_training" / "negative_images"
    desktop_path.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 Negative images will be saved to: {desktop_path}")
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
    
    print("✅ Camera started - Negative image capture ready!")
    print("🎯 Show objects that should NOT be detected as phones")
    print("=" * 50)
    
    photo_count = 0
    last_capture_time = 0
    capture_interval = 2.0  # 2 second interval for negative images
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
                    filename = f"negative_{timestamp}.jpg"
                    filepath = desktop_path / filename
                    
                    # Save photo
                    cv2.imwrite(str(filepath), frame)
                    photo_count += 1
                    last_capture_time = current_time
                    
                    print(f"📸 Negative captured: {filename} ({photo_count} total)")
                
                time.sleep(0.1)
    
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
        cv2.putText(frame, "NEGATIVE IMAGES - Show objects that are NOT phones", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Negative images captured: {photo_count}", (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Show: calculators, books, pens, laptops, watches", (10, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, "Photos taken every 2 seconds", (10, 120), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, "Press 'q' to quit", (10, 150), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Add countdown indicator
        time_since_last = time.time() - last_capture_time
        if time_since_last < capture_interval:
            countdown = capture_interval - time_since_last
            cv2.putText(frame, f"Next capture in: {countdown:.1f}s", (10, 180), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Show frame
        cv2.imshow('Negative Image Capture - Every 2 Seconds', frame)
        
        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
    
    # Cleanup
    running = False
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n" + "=" * 50)
    print("🎉 Negative Image Capture Complete!")
    print("=" * 50)
    print(f"📸 Total negative images captured: {photo_count}")
    print(f"📁 Location: {desktop_path}")
    print("\n📋 Next steps:")
    print("1. Review negative images")
    print("2. Ensure no phones are in negative images")
    print("3. Use these for training to reduce false positives")
    print("4. Combine with positive images for balanced training")
    print("=" * 50)

if __name__ == "__main__":
    negative_capture() 