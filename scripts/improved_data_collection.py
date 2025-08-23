#!/usr/bin/env python3
"""
Improved Data Collection for Better Model Accuracy
Collects more diverse negative images to reduce false positives
"""
import cv2
import os
from pathlib import Path
import time
from datetime import datetime
import threading

def improved_negative_capture():
    print("🎯 Improved Negative Image Collection")
    print("=" * 50)
    print("Goal: Collect diverse negative images to reduce false positives")
    print("Target: 200+ negative images for better model accuracy")
    print("=" * 50)
    
    # Setup paths
    desktop_path = Path.home() / "Desktop" / "iphone_training" / "improved_negatives"
    desktop_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    print("📸 Camera initialized successfully")
    
    photo_count = 0
    last_capture_time = time.time()
    capture_interval = 2.0  # Capture every 2 seconds
    running = True
    
    def capture_photo():
        nonlocal photo_count, last_capture_time
        while running:
            current_time = time.time()
            if current_time - last_capture_time >= capture_interval:
                ret, frame = cap.read()
                if ret:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"improved_negative_{timestamp}.jpg"
                    filepath = desktop_path / filename
                    cv2.imwrite(str(filepath), frame)
                    photo_count += 1
                    last_capture_time = current_time
                    print(f"📸 Improved negative captured: {filename} ({photo_count} total)")
            time.sleep(0.1)
    
    # Start capture thread
    capture_thread = threading.Thread(target=capture_photo)
    capture_thread.daemon = True
    capture_thread.start()
    
    print("\n🎯 Instructions for Better Negative Images:")
    print("1. Show calculators, books, pens, laptops")
    print("2. Show empty desks, backgrounds, walls")
    print("3. Show hands without phones")
    print("4. Show other electronic devices")
    print("5. Show different lighting conditions")
    print("6. Show different angles and distances")
    print("7. Show objects that could be confused with phones")
    
    print(f"\n📁 Saving to: {desktop_path}")
    print("⏱️ Capturing every 2 seconds automatically")
    print("Press 'q' to quit when you have enough images")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add overlay with instructions
        cv2.rectangle(frame, (5, 5), (600, 200), (0, 0, 0), -1)
        cv2.rectangle(frame, (5, 5), (600, 200), (255, 255, 255), 2)
        
        cv2.putText(frame, "IMPROVED NEGATIVE COLLECTION", (15, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Images captured: {photo_count}", (15, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(frame, "Show: calculators, books, empty desks", (15, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "hands without phones, backgrounds", (15, 115), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "different lighting, angles", (15, 140), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Press 'q' to quit", (15, 170), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Show countdown
        time_since_last = time.time() - last_capture_time
        if time_since_last < capture_interval:
            countdown = capture_interval - time_since_last
            cv2.putText(frame, f"Next capture in: {countdown:.1f}s", (15, 195), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
        cv2.imshow('Improved Negative Image Collection', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
    
    running = False
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n🎉 Improved negative collection complete!")
    print(f"📸 Total images captured: {photo_count}")
    print(f"📁 Location: {desktop_path}")
    print("\n💡 Next steps:")
    print("1. Review the images for quality")
    print("2. Delete any blurry or poor quality images")
    print("3. Run the improved training script")

def collect_background_variations():
    print("\n🌍 Background Variation Collection")
    print("=" * 50)
    print("Collecting diverse background images to reduce false positives")
    
    # Setup paths
    desktop_path = Path.home() / "Desktop" / "iphone_training" / "background_variations"
    desktop_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    photo_count = 0
    last_capture_time = time.time()
    capture_interval = 3.0  # Capture every 3 seconds
    running = True
    
    def capture_background():
        nonlocal photo_count, last_capture_time
        while running:
            current_time = time.time()
            if current_time - last_capture_time >= capture_interval:
                ret, frame = cap.read()
                if ret:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"background_{timestamp}.jpg"
                    filepath = desktop_path / filename
                    cv2.imwrite(str(filepath), frame)
                    photo_count += 1
                    last_capture_time = current_time
                    print(f"🌍 Background captured: {filename} ({photo_count} total)")
            time.sleep(0.1)
    
    # Start capture thread
    capture_thread = threading.Thread(target=capture_background)
    capture_thread.daemon = True
    capture_thread.start()
    
    print("\n🌍 Background Collection Instructions:")
    print("1. Show empty desks and tables")
    print("2. Show walls and corners")
    print("3. Show different room backgrounds")
    print("4. Show various lighting conditions")
    print("5. Show different camera angles")
    print("6. Show cluttered and clean backgrounds")
    
    print(f"\n📁 Saving to: {desktop_path}")
    print("⏱️ Capturing every 3 seconds")
    print("Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add overlay
        cv2.rectangle(frame, (5, 5), (500, 150), (0, 0, 0), -1)
        cv2.rectangle(frame, (5, 5), (500, 150), (255, 255, 255), 2)
        
        cv2.putText(frame, "BACKGROUND VARIATION COLLECTION", (15, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(frame, f"Backgrounds captured: {photo_count}", (15, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(frame, "Show: empty desks, walls, corners", (15, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "different lighting, angles", (15, 115), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Press 'q' to quit", (15, 140), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow('Background Variation Collection', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
    
    running = False
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n🎉 Background collection complete!")
    print(f"🌍 Total backgrounds captured: {photo_count}")

if __name__ == "__main__":
    print("🎯 Improved Data Collection for Better Model Accuracy")
    print("=" * 60)
    print("This will help reduce false positives and improve accuracy")
    print("=" * 60)
    
    choice = input("\nChoose collection type:\n1. Improved negative images\n2. Background variations\n3. Both\nEnter choice (1-3): ")
    
    if choice == "1":
        improved_negative_capture()
    elif choice == "2":
        collect_background_variations()
    elif choice == "3":
        improved_negative_capture()
        print("\n" + "=" * 50)
        collect_background_variations()
    else:
        print("❌ Invalid choice") 