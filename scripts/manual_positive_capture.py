#!/usr/bin/env python3
"""
Manual Positive Image Capture
Spacebar-controlled capture for precise phone images
"""
import cv2
import os
from pathlib import Path
import time
from datetime import datetime

def manual_positive_capture():
    print("📱 Manual Positive Image Capture")
    print("=" * 50)
    print("Capture phone images with precise control")
    print("SPACEBAR: Take photo")
    print("q: Quit")
    print("=" * 50)
    
    # Setup paths
    desktop_path = Path.home() / "Desktop" / "advanced_training" / "phone_on_desk"
    desktop_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    print("📸 Camera initialized successfully")
    print(f"📁 Saving to: {desktop_path}")
    
    photo_count = 0
    last_capture_time = 0
    capture_cooldown = 0.5  # Prevent rapid captures
    
    print("\n🎯 Instructions:")
    print("1. Hold your phone in different positions")
    print("2. Press SPACEBAR when ready to capture")
    print("3. Try different angles and lighting")
    print("4. Make sure phone is clearly visible")
    print("5. Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add overlay with instructions
        cv2.rectangle(frame, (5, 5), (500, 180), (0, 0, 0), -1)
        cv2.rectangle(frame, (5, 5), (500, 180), (255, 255, 255), 2)
        
        cv2.putText(frame, "MANUAL PHONE CAPTURE", (15, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Photos captured: {photo_count}", (15, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(frame, "SPACEBAR: Take photo", (15, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Hold phone in different positions", (15, 115), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Try different angles and lighting", (15, 140), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "q: Quit", (15, 165), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Show capture status
        current_time = time.time()
        if current_time - last_capture_time < capture_cooldown:
            cv2.putText(frame, "CAPTURING...", (15, 195), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        else:
            cv2.putText(frame, "Ready to capture", (15, 195), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        cv2.imshow('Manual Phone Capture', frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == 32:  # Spacebar
            current_time = time.time()
            if current_time - last_capture_time >= capture_cooldown:
                # Capture image
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                filename = f"phone_on_desk_{timestamp}.jpg"
                filepath = desktop_path / filename
                cv2.imwrite(str(filepath), frame)
                photo_count += 1
                last_capture_time = current_time
                print(f"📸 Captured: {filename} ({photo_count} total)")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n🎉 Manual capture complete!")
    print(f"📸 Total images captured: {photo_count}")
    print(f"📁 Location: {desktop_path}")
    print("\n💡 Next steps:")
    print("1. Review the images for quality")
    print("2. Make sure phones are clearly visible")
    print("3. Label the images if needed")
    print("4. Retrain the model")

if __name__ == "__main__":
    manual_positive_capture() 