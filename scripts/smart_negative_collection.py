#!/usr/bin/env python3
"""
Smart Negative Collection - Focus on Object Diversity
Collects diverse objects in your background to improve model accuracy
"""
import cv2
import os
from pathlib import Path
import time
from datetime import datetime
import threading

def smart_negative_collection():
    print("🧠 Smart Negative Collection Strategy")
    print("=" * 50)
    print("Focus: Object diversity in your background")
    print("Goal: Teach model what NOT to detect as phones")
    print("=" * 50)
    
    # Setup paths
    desktop_path = Path.home() / "Desktop" / "iphone_training" / "smart_negatives"
    desktop_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    print("📸 Camera initialized successfully")
    
    photo_count = 0
    last_capture_time = time.time()
    capture_interval = 2.0
    running = True
    
    def capture_photo():
        nonlocal photo_count, last_capture_time
        while running:
            current_time = time.time()
            if current_time - last_capture_time >= capture_interval:
                ret, frame = cap.read()
                if ret:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"smart_negative_{timestamp}.jpg"
                    filepath = desktop_path / filename
                    cv2.imwrite(str(filepath), frame)
                    photo_count += 1
                    last_capture_time = current_time
                    print(f"📸 Smart negative captured: {filename} ({photo_count} total)")
            time.sleep(0.1)
    
    # Start capture thread
    capture_thread = threading.Thread(target=capture_photo)
    capture_thread.daemon = True
    capture_thread.start()
    
    print("\n🎯 Smart Collection Strategy:")
    print("✅ SAME BACKGROUND = GOOD (consistent training)")
    print("✅ DIFFERENT OBJECTS = KEY (teach what's NOT a phone)")
    print("✅ VARIED POSITIONS = IMPORTANT (different angles)")
    print("✅ LIGHTING CHANGES = HELPFUL (natural variations)")
    
    print("\n📋 Object Categories to Collect:")
    print("1. 📱 Electronic devices (calculators, laptops, tablets)")
    print("2. 📚 Academic items (books, notebooks, papers)")
    print("3. ✏️ Writing tools (pens, pencils, highlighters)")
    print("4. 🖐️ Hands without phones (empty hands, gestures)")
    print("5. 🎒 Personal items (watches, jewelry, bags)")
    print("6. 🪑 Furniture parts (desk edges, chair parts)")
    print("7. 💡 Lighting variations (shadows, reflections)")
    
    print(f"\n📁 Saving to: {desktop_path}")
    print("⏱️ Capturing every 2 seconds")
    print("Press 'q' to quit when you have enough variety")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add overlay with smart instructions
        cv2.rectangle(frame, (5, 5), (650, 220), (0, 0, 0), -1)
        cv2.rectangle(frame, (5, 5), (650, 220), (255, 255, 255), 2)
        
        cv2.putText(frame, "SMART NEGATIVE COLLECTION", (15, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Images captured: {photo_count}", (15, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(frame, "Strategy: Same background, different objects", (15, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Show: calculators, books, hands, laptops", (15, 115), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "pens, watches, empty areas", (15, 140), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Try different positions and angles", (15, 165), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Press 'q' to quit", (15, 190), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Show countdown
        time_since_last = time.time() - last_capture_time
        if time_since_last < capture_interval:
            countdown = capture_interval - time_since_last
            cv2.putText(frame, f"Next capture in: {countdown:.1f}s", (15, 215), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
        cv2.imshow('Smart Negative Collection', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
    
    running = False
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n🎉 Smart negative collection complete!")
    print(f"📸 Total images captured: {photo_count}")
    print(f"📁 Location: {desktop_path}")
    print("\n💡 Why this approach works:")
    print("✅ Consistent background = Reliable training")
    print("✅ Object diversity = Better generalization")
    print("✅ Realistic conditions = Matches actual usage")
    print("✅ Focused learning = Clear phone vs non-phone distinction")

if __name__ == "__main__":
    smart_negative_collection() 