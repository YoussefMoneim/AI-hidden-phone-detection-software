# Calculator Negative Image Collection
# Collect images of calculators to reduce false positives

import cv2
import os
import threading
import time
from datetime import datetime

def capture_calculator_images():
    """Capture calculator images for negative training data"""
    
    # Create directory for calculator images
    output_dir = "~/Desktop/calculator_negatives"
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    print("🚀 Calculator Negative Image Collection")
    print("=" * 50)
    print("Instructions:")
    print("1. Show different calculators in various positions")
    print("2. Show calculators at different angles")
    print("3. Show calculators with different lighting")
    print("4. Press 'q' to quit")
    print("=" * 50)
    
    image_count = 0
    capture_interval = 2  # Capture every 2 seconds
    
    def capture_thread():
        nonlocal image_count
        while True:
            time.sleep(capture_interval)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"calculator_{timestamp}.jpg"
                    filepath = os.path.join(output_dir, filename)
                    cv2.imwrite(filepath, frame)
                    image_count += 1
                    print(f"📸 Captured calculator image {image_count}: {filename}")
    
    # Start capture thread
    capture_thread = threading.Thread(target=capture_thread, daemon=True)
    capture_thread.start()
    
    # Main display loop
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Display frame
        cv2.imshow('Calculator Collection - Press Q to quit', frame)
        
        # Check for quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"✅ Collection complete! Captured {image_count} calculator images")
    print(f"📁 Images saved to: {output_dir}")

if __name__ == "__main__":
    capture_calculator_images() 