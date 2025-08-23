#!/usr/bin/env python3
"""
Simple Camera Comparison - Show Both Models Side by Side
Just open camera and run both models for easy photo capture
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time

def add_title_with_background(image, title, position, font_scale=1.0, thickness=2):
    """Add title with semi-transparent background box"""
    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
    
    # Calculate background box coordinates
    padding = 10
    x1 = position[0] - padding
    y1 = position[1] - text_height - padding
    x2 = position[0] + text_width + padding
    y2 = position[1] + baseline + padding
    
    # Create semi-transparent background (opacity 0.7)
    overlay = image.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, image, 0.3, 0, image)
    
    # Add text
    cv2.putText(image, title, position, cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness)

def main():
    print("🚀 Loading models...")
    
    # Load YOUR custom model (trained on 1500 images)
    try:
        custom_model = YOLO("bestreal1500.pt")  # Your custom model
        print("✅ Custom model loaded: bestreal1500.pt (YOUR MODEL - 1500 images)")
    except Exception as e:
        print(f"❌ Could not load custom model: {e}")
        return
    
    # Load standard YOLO model
    try:
        standard_model = YOLO("yolov8n.pt")  # Standard YOLO
        print("✅ Standard model loaded: yolov8n.pt (STANDARD YOLO)")
    except Exception as e:
        print(f"❌ Could not load standard model: {e}")
        return
    
    print("📸 Opening camera...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Could not open camera")
        return
    
    # Set high resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    print("🎯 Camera ready! Press 'q' to quit")
    print("📱 Position your phone in challenging scenarios")
    print("📸 Take screenshots to show the difference")
    print("")
    print("LEFT SIDE: YOUR CUSTOM MODEL (bestreal1500.pt) - Green boxes")
    print("RIGHT SIDE: STANDARD YOLO (yolov8n.pt) - Red boxes (PHONES ONLY)")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        
        # Create copies for each model
        custom_frame = frame.copy()
        standard_frame = frame.copy()
        
        # Run YOUR custom model (bestreal1500.pt)
        custom_results = custom_model(custom_frame, conf=0.25)
        
        # Run standard YOLO model (yolov8n.pt)
        standard_results = standard_model(standard_frame, conf=0.25)
        
        # Draw YOUR custom model detections (Green)
        if custom_results and len(custom_results) > 0:
            for result in custom_results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        if box.conf > 0.25:
                            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                            conf = box.conf[0].cpu().numpy()
                            cv2.rectangle(custom_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 3)
                            cv2.putText(custom_frame, f"Phone: {conf:.2f}", (int(x1), int(y1)-10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Draw standard YOLO detections (Red) - PHONES ONLY
        if standard_results and len(standard_results) > 0:
            for result in standard_results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        if box.conf > 0.25:
                            # Get class ID and name
                            cls_id = int(box.cls[0].cpu().numpy())
                            conf = box.conf[0].cpu().numpy()
                            
                            # Standard YOLO class names for phones
                            # Class 67: cell phone, Class 77: cell phone (in some versions)
                            phone_classes = [67, 77]
                            
                            # Only show phone detections
                            if cls_id in phone_classes:
                                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                                cv2.rectangle(standard_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 3)
                                cv2.putText(standard_frame, f"Phone: {conf:.2f}", (int(x1), int(y1)-10), 
                                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Create side-by-side display
        height, width = frame.shape[:2]
        combined = np.zeros((height, width * 2, 3), dtype=np.uint8)
        
        # Place frames side by side
        combined[:, :width] = custom_frame
        combined[:, width:] = standard_frame
        
        # Add titles with semi-transparent backgrounds
        # Left side - Your custom model
        add_title_with_background(combined, "YOUR CUSTOM MODEL", (20, 50), font_scale=1.2, thickness=2)
        add_title_with_background(combined, "bestreal1500.pt (1500 images)", (20, 80), font_scale=0.8, thickness=2)
        
        # Right side - Standard YOLO
        add_title_with_background(combined, "STANDARD YOLO", (width + 20, 50), font_scale=1.2, thickness=2)
        add_title_with_background(combined, "yolov8n.pt (PHONES ONLY)", (width + 20, 80), font_scale=0.8, thickness=2)
        
        # Count phone detections for each model
        custom_count = 0
        if custom_results and len(custom_results) > 0:
            custom_count = len(custom_results[0].boxes) if custom_results[0].boxes is not None else 0
        
        standard_count = 0
        if standard_results and len(standard_results) > 0:
            boxes = standard_results[0].boxes
            if boxes is not None:
                for box in boxes:
                    if box.conf > 0.25:
                        cls_id = int(box.cls[0].cpu().numpy())
                        # Only count phone classes
                        if cls_id in [67, 77]:  # cell phone classes
                            standard_count += 1
        
        # Add detection count with background
        add_title_with_background(combined, f"Phone Detections: {custom_count}", (20, height - 60), font_scale=0.9, thickness=2)
        add_title_with_background(combined, f"Phone Detections: {standard_count}", (width + 20, height - 60), font_scale=0.9, thickness=2)
        
        # Show combined view
        cv2.imshow("YOUR MODEL vs STANDARD YOLO - Press 'q' to quit", combined)
        
        # Check for quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Camera closed")

if __name__ == "__main__":
    main()
