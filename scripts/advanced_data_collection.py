#!/usr/bin/env python3
"""
Advanced Data Collection for Exam-Like Scenarios
Captures diverse phone positions and angles for better training
"""
import cv2
import os
from pathlib import Path
import time
from datetime import datetime
import threading
import random

def advanced_data_collection():
    print("📚 Advanced Data Collection - Exam-Like Scenarios")
    print("=" * 60)
    print("This will capture diverse phone positions for better training")
    print("=" * 60)
    
    # Create organized folders
    desktop_path = Path.home() / "Desktop" / "advanced_training"
    scenarios = {
        "phone_on_desk": desktop_path / "phone_on_desk",
        "phone_in_hand": desktop_path / "phone_in_hand", 
        "phone_hidden": desktop_path / "phone_hidden",
        "phone_edge": desktop_path / "phone_edge",
        "phone_partial": desktop_path / "phone_partial",
        "negative_calculator": desktop_path / "negative_calculator",
        "negative_books": desktop_path / "negative_books",
        "negative_laptop": desktop_path / "negative_laptop"
    }
    
    for folder in scenarios.values():
        folder.mkdir(parents=True, exist_ok=True)
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Cannot open camera")
        return
    
    print("📋 Data Collection Scenarios:")
    print("1. Phone on desk (normal position)")
    print("2. Phone in hand (suspicious)")
    print("3. Phone hidden (partially visible)")
    print("4. Phone at edge of frame")
    print("5. Phone partially covered")
    print("6. Calculator (negative)")
    print("7. Books/papers (negative)")
    print("8. Laptop (negative)")
    print("=" * 60)
    
    current_scenario = "phone_on_desk"
    photo_count = {scenario: 0 for scenario in scenarios.keys()}
    capture_interval = 2.0
    running = True
    
    def capture_photos():
        nonlocal photo_count, current_scenario
        while running:
            time.sleep(capture_interval)
            ret, frame = cap.read()
            if ret:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                filename = f"{current_scenario}_{timestamp}.jpg"
                filepath = scenarios[current_scenario] / filename
                cv2.imwrite(str(filepath), frame)
                photo_count[current_scenario] += 1
                print(f"📸 Captured: {filename} ({photo_count[current_scenario]} total)")
    
    capture_thread = threading.Thread(target=capture_photos)
    capture_thread.daemon = True
    capture_thread.start()
    
    print("🎮 Controls:")
    print("1-8: Switch scenarios")
    print("SPACE: Manual capture")
    print("q: Quit")
    print("=" * 60)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add overlay
        cv2.putText(frame, f"Scenario: {current_scenario}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Photos: {photo_count[current_scenario]}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Add scenario-specific instructions
        if current_scenario == "phone_on_desk":
            cv2.putText(frame, "Place phone flat on desk", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        elif current_scenario == "phone_in_hand":
            cv2.putText(frame, "Hold phone in hand", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        elif current_scenario == "phone_hidden":
            cv2.putText(frame, "Partially hide phone", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        elif current_scenario == "phone_edge":
            cv2.putText(frame, "Place phone at edge", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        elif current_scenario == "phone_partial":
            cv2.putText(frame, "Cover part of phone", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        elif current_scenario == "negative_calculator":
            cv2.putText(frame, "Show calculator only", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        elif current_scenario == "negative_books":
            cv2.putText(frame, "Show books/papers", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        elif current_scenario == "negative_laptop":
            cv2.putText(frame, "Show laptop only", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        cv2.putText(frame, "1-8: Switch scenarios | SPACE: Manual | q: Quit", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow('Advanced Data Collection', frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('1'):
            current_scenario = "phone_on_desk"
        elif key == ord('2'):
            current_scenario = "phone_in_hand"
        elif key == ord('3'):
            current_scenario = "phone_hidden"
        elif key == ord('4'):
            current_scenario = "phone_edge"
        elif key == ord('5'):
            current_scenario = "phone_partial"
        elif key == ord('6'):
            current_scenario = "negative_calculator"
        elif key == ord('7'):
            current_scenario = "negative_books"
        elif key == ord('8'):
            current_scenario = "negative_laptop"
        elif key == ord(' '):
            # Manual capture
            ret, frame = cap.read()
            if ret:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                filename = f"{current_scenario}_manual_{timestamp}.jpg"
                filepath = scenarios[current_scenario] / filename
                cv2.imwrite(str(filepath), frame)
                photo_count[current_scenario] += 1
                print(f"📸 Manual capture: {filename}")
    
    running = False
    cap.release()
    cv2.destroyAllWindows()
    
    print("=" * 60)
    print("📊 Collection Summary:")
    for scenario, count in photo_count.items():
        print(f"{scenario}: {count} photos")
    
    total_positive = sum(photo_count[s] for s in scenarios.keys() if not s.startswith("negative"))
    total_negative = sum(photo_count[s] for s in scenarios.keys() if s.startswith("negative"))
    
    print(f"Total positive samples: {total_positive}")
    print(f"Total negative samples: {total_negative}")
    print("=" * 60)
    print("🎯 Next steps:")
    print("1. Label the positive images (phones)")
    print("2. Create empty labels for negative images")
    print("3. Retrain the model")
    print("=" * 60)

if __name__ == "__main__":
    advanced_data_collection() 