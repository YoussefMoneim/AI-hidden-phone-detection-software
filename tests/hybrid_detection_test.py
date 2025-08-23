#!/usr/bin/env python3
"""
Hybrid Detection System
Combines default YOLOv8 model with custom trained model for optimal performance
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
import os
import argparse
from datetime import datetime
import json

class HybridDetectionSystem:
    def __init__(self, custom_model_path=None):
        self.default_model = None
        self.custom_model = None
        self.cap = None
        self.custom_model_path = custom_model_path
        
        self.detection_stats = {
            'total_frames': 0,
            'default_detections': 0,
            'custom_detections': 0,
            'hybrid_detections': 0,
            'phone_detections': 0,
            'watch_detections': 0,
            'calculator_detections': 0,
            'high_confidence_detections': 0,
            'detection_times': []
        }
        
        # Class mappings
        self.default_classes = {
            67: 'cell phone',  # COCO class for cell phone
            77: 'cell phone'   # Alternative COCO class
        }
        
        self.custom_classes = ['phone', 'watch', 'calculator']
        
        # Confidence thresholds
        self.default_confidence = 0.6
        self.custom_confidence = 0.5
        
        # Colors
        self.colors = {
            'default': (0, 255, 255),    # Yellow for default model
            'custom': (0, 255, 0),       # Green for custom model
            'hybrid': (255, 0, 255)      # Magenta for hybrid
        }
    
    def load_models(self):
        """Load both default and custom models"""
        print("🔧 Loading models...")
        
        try:
            # Load default YOLOv8 model
            self.default_model = YOLO('yolov8n.pt')
            print("✅ Loaded default YOLOv8n model")
            
            # Load custom model if available
            if self.custom_model_path and os.path.exists(self.custom_model_path):
                self.custom_model = YOLO(self.custom_model_path)
                print(f"✅ Loaded custom model: {self.custom_model_path}")
            else:
                print("⚠️  Custom model not found, using default only")
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading models: {e}")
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
    
    def detect_with_default_model(self, frame):
        """Detect objects with default YOLOv8 model"""
        if self.default_model is None:
            return []
        
        results = self.default_model(frame, conf=self.default_confidence, iou=0.45, verbose=False)
        detections = []
        
        if results and len(results) > 0:
            result = results[0]
            
            if result.boxes is not None:
                for box in result.boxes:
                    bbox = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    
                    # Check if it's a phone-related class
                    if class_id in self.default_classes:
                        detection = {
                            'model': 'default',
                            'class_name': 'phone',
                            'confidence': confidence,
                            'bbox': bbox,
                            'class_id': class_id
                        }
                        detections.append(detection)
        
        return detections
    
    def detect_with_custom_model(self, frame):
        """Detect objects with custom trained model"""
        if self.custom_model is None:
            return []
        
        results = self.custom_model(frame, conf=self.custom_confidence, iou=0.45, verbose=False)
        detections = []
        
        if results and len(results) > 0:
            result = results[0]
            
            if result.boxes is not None:
                for box in result.boxes:
                    bbox = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    
                    # Get class name
                    if class_id < len(self.custom_classes):
                        class_name = self.custom_classes[class_id]
                    else:
                        class_name = f"class_{class_id}"
                    
                    detection = {
                        'model': 'custom',
                        'class_name': class_name,
                        'confidence': confidence,
                        'bbox': bbox,
                        'class_id': class_id
                    }
                    detections.append(detection)
        
        return detections
    
    def merge_detections(self, default_detections, custom_detections):
        """Merge and deduplicate detections from both models"""
        merged = []
        
        # Add all custom detections
        merged.extend(custom_detections)
        
        # Add default detections that don't overlap significantly with custom ones
        for default_det in default_detections:
            should_add = True
            
            for custom_det in custom_detections:
                if self.calculate_iou(default_det['bbox'], custom_det['bbox']) > 0.3:
                    should_add = False
                    break
            
            if should_add:
                merged.append(default_det)
        
        return merged
    
    def calculate_iou(self, bbox1, bbox2):
        """Calculate Intersection over Union between two bounding boxes"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # Calculate intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i <= x1_i or y2_i <= y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Calculate union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def detect_objects(self, frame):
        """Run hybrid detection"""
        start_time = time.time()
        
        # Run both models
        default_detections = self.detect_with_default_model(frame)
        custom_detections = self.detect_with_custom_model(frame)
        
        # Merge detections
        merged_detections = self.merge_detections(default_detections, custom_detections)
        
        detection_time = time.time() - start_time
        self.detection_stats['detection_times'].append(detection_time)
        
        # Update statistics
        self.detection_stats['default_detections'] += len(default_detections)
        self.detection_stats['custom_detections'] += len(custom_detections)
        self.detection_stats['hybrid_detections'] += len(merged_detections)
        
        for det in merged_detections:
            if det['class_name'] == 'phone':
                self.detection_stats['phone_detections'] += 1
            elif det['class_name'] == 'watch':
                self.detection_stats['watch_detections'] += 1
            elif det['class_name'] == 'calculator':
                self.detection_stats['calculator_detections'] += 1
            
            if det['confidence'] > 0.8:
                self.detection_stats['high_confidence_detections'] += 1
        
        return frame, merged_detections
    
    def draw_detections(self, frame, detections):
        """Draw detections with model-specific styling"""
        for detection in detections:
            bbox = detection['bbox']
            class_name = detection['class_name']
            confidence = detection['confidence']
            model = detection['model']
            
            # Get color based on model
            color = self.colors.get(model, (255, 255, 255))
            
            # Draw bounding box
            x1, y1, x2, y2 = map(int, bbox)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
            
            # Create label text
            label = f"{model.upper()}: {class_name.upper()} {confidence:.2f}"
            
            # Draw label background
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
            cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), (x1 + label_size[0], y1), color, -1)
            
            # Draw label text
            cv2.putText(frame, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Add model indicator
            if model == 'default':
                cv2.putText(frame, "🔍", (x1 + 10, y1 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            elif model == 'custom':
                cv2.putText(frame, "🎯", (x1 + 10, y1 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        return frame
    
    def display_stats(self, frame):
        """Display real-time statistics"""
        avg_time = np.mean(self.detection_stats['detection_times'][-30:]) if self.detection_stats['detection_times'] else 0
        
        stats_text = [
            f"Hybrid Detection System",
            f"Frames: {self.detection_stats['total_frames']}",
            f"Default: {self.detection_stats['default_detections']}",
            f"Custom: {self.detection_stats['custom_detections']}",
            f"Hybrid: {self.detection_stats['hybrid_detections']}",
            f"Phones: {self.detection_stats['phone_detections']}",
            f"High Conf: {self.detection_stats['high_confidence_detections']}",
            f"Avg Time: {avg_time*1000:.1f}ms"
        ]
        
        # Draw stats background
        for i, text in enumerate(stats_text):
            y_pos = 30 + i * 25
            cv2.rectangle(frame, (10, y_pos - 20), (400, y_pos + 5), (0, 0, 0), -1)
            cv2.putText(frame, text, (15, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def run_test(self, duration=60):
        """Run the hybrid detection test"""
        print("🎯 Hybrid Detection System Test")
        print("=" * 50)
        print("Combines default YOLOv8n + custom trained model")
        print("Instructions:")
        print("1. Test with phones, watches, and calculators")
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
            
            # Detect objects
            frame, detections = self.detect_objects(frame)
            
            # Draw detections
            frame = self.draw_detections(frame, detections)
            
            # Display statistics
            frame = self.display_stats(frame)
            
            # Show frame
            cv2.imshow('Hybrid Detection System', frame)
            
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
        print("\n📊 Final Hybrid Detection Statistics")
        print("=" * 50)
        
        total_frames = self.detection_stats['total_frames']
        if total_frames == 0:
            print("❌ No frames processed")
            return
        
        # Calculate rates
        default_rate = (self.detection_stats['default_detections'] / total_frames) * 100
        custom_rate = (self.detection_stats['custom_detections'] / total_frames) * 100
        hybrid_rate = (self.detection_stats['hybrid_detections'] / total_frames) * 100
        phone_rate = (self.detection_stats['phone_detections'] / total_frames) * 100
        high_conf_rate = (self.detection_stats['high_confidence_detections'] / total_frames) * 100
        
        # Calculate performance metrics
        avg_detection_time = np.mean(self.detection_stats['detection_times']) if self.detection_stats['detection_times'] else 0
        fps = total_frames / 60
        
        print(f"🔍 Default Model Rate: {default_rate:.1f}%")
        print(f"🎯 Custom Model Rate: {custom_rate:.1f}%")
        print(f"🚀 Hybrid Detection Rate: {hybrid_rate:.1f}%")
        print(f"📱 Phone Detection Rate: {phone_rate:.1f}%")
        print(f"🎯 High Confidence Rate: {high_conf_rate:.1f}%")
        print(f"⚡ Average Detection Time: {avg_detection_time*1000:.1f}ms")
        print(f"🎬 Average FPS: {fps:.1f}")
        
        # Save results
        self.save_test_results()
    
    def save_test_results(self):
        """Save test results to file"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'custom_model_path': self.custom_model_path,
            'statistics': self.detection_stats,
            'test_duration': '60 seconds',
            'model_type': 'hybrid'
        }
        
        results_file = f"hybrid_detection_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Results saved to: {results_file}")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Test hybrid detection system')
    parser.add_argument('--model', type=str, help='Path to custom trained model')
    parser.add_argument('--duration', type=int, default=60, help='Test duration in seconds')
    
    args = parser.parse_args()
    
    print("🚀 Hybrid Detection System")
    print("=" * 50)
    
    # Initialize system
    system = HybridDetectionSystem(custom_model_path=args.model)
    
    # Load models
    if not system.load_models():
        return
    
    # Start camera
    if not system.start_camera():
        return
    
    # Run test
    system.run_test(duration=args.duration)
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    main() 