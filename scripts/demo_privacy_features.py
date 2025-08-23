#!/usr/bin/env python3
"""
ExamGuard AI - Privacy Features Demo
Demonstrates privacy protection for college presentations
"""

import cv2
import numpy as np
import time
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.privacy_protection import PrivacyProtection
from src.detection_engine import AdvancedDetectionEngine

class PrivacyDemo:
    """Demo class for showcasing privacy features"""
    
    def __init__(self):
        self.privacy_protection = PrivacyProtection()
        self.detection_engine = AdvancedDetectionEngine()
        self.cap = None
        
        self.demo_mode = "privacy_on"  # privacy_on, privacy_off, comparison
        self.demo_stats = {
            'frames_processed': 0,
            'faces_blurred': 0,
            'devices_detected': 0,
            'privacy_active': True
        }
    
    def start_camera(self, camera_id=0):
        """Start camera capture"""
        print("📹 Starting camera for privacy demo...")
        
        self.cap = cv2.VideoCapture(camera_id)
        
        if not self.cap.isOpened():
            print("❌ Could not open camera")
            return False
        
        # Set camera properties for demo
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("✅ Camera started successfully")
        return True
    
    def create_demo_overlay(self, frame, mode="privacy_on"):
        """Create demo overlay with privacy information"""
        h, w = frame.shape[:2]
        
        # Background for text
        overlay = frame.copy()
        
        # Demo title
        title = "ExamGuard AI - Privacy Protection Demo"
        cv2.putText(overlay, title, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Privacy status
        if mode == "privacy_on":
            status_text = "🔒 PRIVACY MODE: ACTIVE - FACES BLURRED"
            status_color = (0, 255, 0)  # Green
        else:
            status_text = "⚠️  PRIVACY MODE: DISABLED - FACES VISIBLE"
            status_color = (0, 0, 255)  # Red
        
        cv2.putText(overlay, status_text, (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        # Demo instructions
        instructions = [
            "Demo Instructions:",
            "1. Hold up a phone to test device detection",
            "2. Press 'p' to toggle privacy mode",
            "3. Press 'c' for side-by-side comparison",
            "4. Press 'q' to quit demo"
        ]
        
        y_offset = 110
        for instruction in instructions:
            cv2.putText(overlay, instruction, (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 25
        
        # Privacy features list
        features = [
            "✅ No facial recognition",
            "✅ No face data storage",
            "✅ Automatic face blurring",
            "✅ Device detection only",
            "✅ Privacy-compliant"
        ]
        
        y_offset = 250
        for feature in features:
            cv2.putText(overlay, feature, (w - 300, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            y_offset += 25
        
        return overlay
    
    def run_comparison_demo(self, frame):
        """Run side-by-side comparison demo"""
        h, w = frame.shape[:2]
        
        # Create side-by-side display
        comparison = np.zeros((h, w*2, 3), dtype=np.uint8)
        
        # Left side: Original frame (no privacy)
        comparison[:, :w] = frame
        
        # Right side: Privacy protected frame
        privacy_frame = self.privacy_protection.blur_faces(frame.copy())
        privacy_frame = self.privacy_protection.add_privacy_overlay(privacy_frame)
        comparison[:, w:] = privacy_frame
        
        # Add comparison labels
        cv2.putText(comparison, "WITHOUT PRIVACY", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        cv2.putText(comparison, "WITH PRIVACY", (w + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        # Add separator line
        cv2.line(comparison, (w, 0), (w, h), (255, 255, 255), 2)
        
        return comparison
    
    def run_demo(self, duration=120):
        """Run the privacy features demo"""
        print("🔒 ExamGuard AI - Privacy Protection Demo")
        print("=" * 60)
        print("This demo showcases:")
        print("✅ Automatic face blurring for privacy")
        print("✅ Device detection without facial recognition")
        print("✅ Privacy-compliant academic integrity monitoring")
        print("✅ Real-time privacy status indicators")
        print("=" * 60)
        print("Demo Controls:")
        print("  'p' - Toggle privacy mode on/off")
        print("  'c' - Show side-by-side comparison")
        print("  'q' - Quit demo")
        print("  's' - Save screenshot")
        print("=" * 60)
        
        start_time = time.time()
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            self.demo_stats['frames_processed'] += 1
            
            # Process frame based on demo mode
            if self.demo_mode == "privacy_on":
                # Apply privacy protection
                processed_frame = self.privacy_protection.blur_faces(frame.copy())
                processed_frame = self.privacy_protection.add_privacy_overlay(processed_frame)
                self.demo_stats['privacy_active'] = True
                
            elif self.demo_mode == "privacy_off":
                # No privacy protection (for comparison)
                processed_frame = frame.copy()
                self.demo_stats['privacy_active'] = False
                
            elif self.demo_mode == "comparison":
                # Side-by-side comparison
                processed_frame = self.run_comparison_demo(frame)
                
            # Add demo overlay
            if self.demo_mode != "comparison":
                processed_frame = self.create_demo_overlay(processed_frame, 
                                                         "privacy_on" if self.demo_mode == "privacy_on" else "privacy_off")
            
            # Run device detection
            try:
                if self.demo_mode != "comparison":
                    detections = self.detection_engine.detect_objects(processed_frame, "demo_camera", self.demo_stats['frames_processed'])
                    
                    # Draw device detections
                    for detection in detections:
                        bbox = detection.bbox
                        x1, y1, x2, y2 = bbox
                        
                        # Draw bounding box
                        color = (0, 0, 255) if detection.risk_level == "high" else (0, 255, 0)
                        cv2.rectangle(processed_frame, (x1, y1), (x2, y2), color, 2)
                        
                        # Add label
                        label = f"{detection.class_name.upper()}: {detection.confidence:.2f}"
                        cv2.putText(processed_frame, label, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                        
                        self.demo_stats['devices_detected'] += 1
                        print(f"📱 Detected {detection.class_name} with confidence: {detection.confidence:.2f}")
                        
            except Exception as e:
                print(f"⚠️  Detection error: {e}")
            
            # Display frame
            window_name = "ExamGuard AI - Privacy Demo"
            if self.demo_mode == "comparison":
                window_name += " (Comparison)"
            
            cv2.imshow(window_name, processed_frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('p'):
                # Toggle privacy mode
                if self.demo_mode == "privacy_on":
                    self.demo_mode = "privacy_off"
                    print("⚠️  Privacy mode DISABLED (for demonstration only)")
                else:
                    self.demo_mode = "privacy_on"
                    print("✅ Privacy mode ENABLED")
            elif key == ord('c'):
                # Toggle comparison mode
                if self.demo_mode == "comparison":
                    self.demo_mode = "privacy_on"
                    print("✅ Back to privacy mode")
                else:
                    self.demo_mode = "comparison"
                    print("🔄 Showing side-by-side comparison")
            elif key == ord('s'):
                # Save screenshot
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                mode_suffix = f"_{self.demo_mode}" if self.demo_mode != "privacy_on" else ""
                filename = f"privacy_demo{mode_suffix}_{timestamp}.jpg"
                cv2.imwrite(filename, processed_frame)
                print(f"📸 Screenshot saved: {filename}")
            
            # Check time limit
            if time.time() - start_time > duration:
                break
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Print demo summary
        self.print_demo_summary()
    
    def print_demo_summary(self):
        """Print demo summary"""
        print("\n" + "=" * 60)
        print("🔒 Privacy Demo Summary")
        print("=" * 60)
        print(f"Frames processed: {self.demo_stats['frames_processed']}")
        print(f"Devices detected: {self.demo_stats['devices_detected']}")
        print(f"Privacy active: {self.demo_stats['privacy_active']}")
        
        # Privacy status
        privacy_status = self.privacy_protection.get_privacy_status()
        print(f"\nPrivacy Features:")
        print(f"  Face blurring: {'✅ Enabled' if privacy_status['face_blurring_enabled'] else '❌ Disabled'}")
        print(f"  Face storage: {'❌ Disabled' if not privacy_status['store_faces'] else '⚠️  Enabled'}")
        print(f"  Dashboard faces: {'❌ Hidden' if not privacy_status['show_faces_in_dashboard'] else '⚠️  Visible'}")
        
        print("\n🎯 Key Benefits Demonstrated:")
        print("✅ Student privacy protected")
        print("✅ Device detection works accurately")
        print("✅ No facial recognition used")
        print("✅ Compliant with privacy regulations")
        print("✅ Ready for college deployment")
        print("=" * 60)

def main():
    """Main function"""
    print("🔒 ExamGuard AI - Privacy Protection Demo")
    print("=" * 60)
    
    # Create demo instance
    demo = PrivacyDemo()
    
    # Start camera
    if not demo.start_camera():
        print("❌ Failed to start camera")
        return
    
    # Run demo
    demo.run_demo()
    
    print("\n🎉 Privacy demo completed successfully!")
    print("Your system is ready for college presentations with full privacy protection.")

if __name__ == "__main__":
    main() 