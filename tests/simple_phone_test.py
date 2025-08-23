#!/usr/bin/env python3
"""
Simple Phone Detection Test
ONLY detects phones with very high confidence to avoid false positives
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
from datetime import datetime

class SimplePhoneTest:
    def __init__(self):
        self.model = None
        self.cap = None
        self.detection_stats = {
            'total_frames': 0,
            'phone_detections': 0,
            'high_confidence_detections': 0
        }
        
        # VERY HIGH confidence threshold to avoid false positives
        self.phone_confidence_threshold = 0.8  # Only detect phones with 80%+ confidence
        
        # YOLOv8 COCO class IDs for phones only
        self.phone_classes = {
            67: 'cell phone',   # YOLOv8 class 67 is cell phone
            77: 'cell phone'    # YOLOv8 class 77 is also cell phone
        }
    
    def load_model(self):
        """Load the detection model"""
        print("🔧 Loading YOLOv8 model...")
        
        try:
            self.model = YOLO('yolov8n.pt')
            print("✅ Model loaded successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def start_camera(self, camera_id=0):
        """Start camera capture"""
        print("📹 Starting camera...")
        
        self.cap = cv2.VideoCapture(camera_id)
        
        if not self.cap.isOpened():
            print("❌ Could not open camera")
            return False
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("✅ Camera started successfully")
        return True
    
    def detect_phones_only(self, frame):
        """Detect ONLY phones with high confidence"""
        if self.model is None:
            return frame, []
        
        # Run detection with high confidence threshold
        results = self.model(frame, conf=self.phone_confidence_threshold, iou=0.45, verbose=False)
        
        detections = []
        
        if results and len(results) > 0:
            result = results[0]
            
            if result.boxes is not None:
                for box in result.boxes:
                    # Get detection info
                    bbox = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    
                    # ONLY process phone classes
                    if class_id in self.phone_classes:
                        class_name = self.phone_classes[class_id]
                        
                        detection = {
                            'class_name': class_name,
                            'confidence': confidence,
                            'bbox': bbox
                        }
                        
                        detections.append(detection)
                        
                        # Update statistics
                        self.detection_stats['phone_detections'] += 1
                        
                        if confidence > 0.9:  # Very high confidence
                            self.detection_stats['high_confidence_detections'] += 1
        
        return frame, detections
    
    def draw_detections(self, frame, detections):
        """Draw phone detections"""
        for detection in detections:
            bbox = detection['bbox']
            class_name = detection['class_name']
            confidence = detection['confidence']
            
            # Draw bounding box in green
            x1, y1, x2, y2 = map(int, bbox)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
            
            # Create label text
            label = f"PHONE: {confidence:.2f}"
            
            # Draw label background
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
            cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), (x1 + label_size[0], y1), (0, 255, 0), -1)
            
            # Draw label text
            cv2.putText(frame, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            
            # Add phone indicator
            cv2.circle(frame, (x1 + 15, y1 + 15), 8, (0, 255, 0), -1)
            cv2.putText(frame, "📱", (x1 + 10, y1 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        return frame
    
    def display_stats(self, frame):
        """Display real-time statistics"""
        stats_text = [
            f"Frames: {self.detection_stats['total_frames']}",
            f"Phone Detections: {self.detection_stats['phone_detections']}",
            f"High Conf (>90%): {self.detection_stats['high_confidence_detections']}",
            f"Confidence Threshold: {self.phone_confidence_threshold*100}%"
        ]
        
        # Draw stats background
        for i, text in enumerate(stats_text):
            y_pos = 30 + i * 25
            cv2.rectangle(frame, (10, y_pos - 20), (300, y_pos + 5), (0, 0, 0), -1)
            cv2.putText(frame, text, (15, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def run_test(self, duration=60):
        """Run the simple phone detection test"""
        print("📱 Simple Phone Detection Test")
        print("=" * 50)
        print("This test ONLY detects phones with high confidence")
        print("Confidence threshold: 80%")
        print("Instructions:")
        print("1. Hold your phone in front of the camera")
        print("2. Try different positions and angles")
        print("3. Press 'q' to quit early")
        print("=" * 50)
        
        start_time = time.time()
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            # Update frame counter
            self.detection_stats['total_frames'] += 1
            
            # Detect phones only
            frame, detections = self.detect_phones_only(frame)
            
            # Draw detections
            frame = self.draw_detections(frame, detections)
            
            # Display statistics
            frame = self.display_stats(frame)
            
            # Show frame
            cv2.imshow('Simple Phone Detection Test', frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            # Check time limit
            if time.time() - start_time > duration:
                break
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Print final statistics
        self.print_final_stats()
    
    def print_final_stats(self):
        """Print final test statistics"""
        print("\n📊 Final Test Statistics")
        print("=" * 50)
        
        total_frames = self.detection_stats['total_frames']
        if total_frames == 0:
            print("❌ No frames processed")
            return
        
        # Calculate rates
        phone_rate = (self.detection_stats['phone_detections'] / total_frames) * 100
        high_conf_rate = (self.detection_stats['high_confidence_detections'] / total_frames) * 100
        
        print(f"📱 Phone Detection Rate: {phone_rate:.1f}%")
        print(f"🎯 High Confidence Rate (>90%): {high_conf_rate:.1f}%")
        print(f"🔍 Confidence Threshold Used: {self.phone_confidence_threshold*100}%")
        
        print(f"\n✅ Test completed!")
        print(f"📈 Total phone detections: {self.detection_stats['phone_detections']}")
        print(f"⭐ High confidence detections: {self.detection_stats['high_confidence_detections']}")

def main():
    """Main function"""
    print("📱 Simple Phone Detection Test")
    print("=" * 50)
    
    # Initialize test
    test = SimplePhoneTest()
    
    # Load model
    if not test.load_model():
        return
    
    # Start camera
    if not test.start_camera():
        return
    
    # Run test
    test.run_test(duration=60)
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    main() 