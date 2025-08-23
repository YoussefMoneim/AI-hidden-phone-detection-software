#!/usr/bin/env python3
"""
Advanced Phone Labeling Tool
With box adjustment capabilities
"""
import cv2
import os
from pathlib import Path
import numpy as np

def advanced_labeling():
    print("📱 Advanced Phone Labeling Tool")
    print("=" * 50)
    print("Instructions:")
    print("1. Click and drag to draw rectangle around phone")
    print("2. Drag corners to adjust box size")
    print("3. Press 's' to save label")
    print("4. Press 'n' for next image")
    print("5. Press 'p' for previous image")
    print("6. Press 'r' to reset current box")
    print("7. Press 'q' to quit")
    print("⚠️ Draw only ONE box per phone!")
    print("💡 For slanted phones, draw the smallest rectangle that contains the phone")
    print("=" * 50)
    
    # Get last night's images
    last_night_path = Path.home() / "Desktop" / "last_night_images" / "phones"
    
    if not last_night_path.exists():
        print("❌ Last night images directory not found!")
        print("💡 Run 'python scripts/process_last_night_images.py' first")
        return
    
    all_images = list(last_night_path.glob("*.jpg"))
    
    if not all_images:
        print("❌ No images found in last night directory!")
        return
    
    # Create labels directory
    labels_dir = Path.home() / "Desktop" / "last_night_labels"
    labels_dir.mkdir(exist_ok=True)
    
    # Check which images are already labeled
    labeled_images = set()
    for label_file in labels_dir.glob("*.txt"):
        labeled_images.add(label_file.stem)
    
    # Filter to only unlabeled images
    unlabeled_images = [img for img in all_images if img.stem not in labeled_images]
    
    print(f"📸 Found {len(all_images)} total images")
    print(f"✅ Already labeled: {len(labeled_images)}")
    print(f"📝 Remaining to label: {len(unlabeled_images)}")
    
    if not unlabeled_images:
        print("🎉 All images are already labeled!")
        return
    
    current_index = 0
    drawing = False
    adjusting = False
    start_point = None
    end_point = None
    selected_corner = None
    
    def mouse_callback(event, x, y, flags, param):
        nonlocal drawing, adjusting, start_point, end_point, selected_corner
        
        if event == cv2.EVENT_LBUTTONDOWN:
            if start_point and end_point:
                # Check if clicking on a corner for adjustment
                corners = [
                    (start_point[0], start_point[1]),  # Top-left
                    (end_point[0], start_point[1]),    # Top-right
                    (start_point[0], end_point[1]),    # Bottom-left
                    (end_point[0], end_point[1])       # Bottom-right
                ]
                
                for i, corner in enumerate(corners):
                    if abs(x - corner[0]) < 10 and abs(y - corner[1]) < 10:
                        adjusting = True
                        selected_corner = i
                        return
            
            # Start new box
            drawing = True
            adjusting = False
            selected_corner = None
            start_point = (x, y)
            end_point = (x, y)
            
        elif event == cv2.EVENT_MOUSEMOVE:
            if drawing:
                end_point = (x, y)
            elif adjusting and selected_corner is not None:
                # Adjust the selected corner
                if selected_corner == 0:  # Top-left
                    start_point = (x, y)
                elif selected_corner == 1:  # Top-right
                    end_point = (x, start_point[1])
                    start_point = (start_point[0], y)
                elif selected_corner == 2:  # Bottom-left
                    end_point = (end_point[0], y)
                    start_point = (x, start_point[1])
                elif selected_corner == 3:  # Bottom-right
                    end_point = (x, y)
            
        elif event == cv2.EVENT_LBUTTONUP:
            if drawing:
                drawing = False
            elif adjusting:
                adjusting = False
                selected_corner = None

    # Create window and set mouse callback
    cv2.namedWindow('Advanced Phone Labeling', cv2.WINDOW_NORMAL)
    cv2.setMouseCallback('Advanced Phone Labeling', mouse_callback)
    
    while current_index < len(unlabeled_images):
        img_path = unlabeled_images[current_index]
        
        # Load image
        image = cv2.imread(str(img_path))
        if image is None:
            print(f"❌ Could not load image: {img_path}")
            current_index += 1
            continue
        
        # Reset drawing variables
        drawing = False
        adjusting = False
        start_point = None
        end_point = None
        selected_corner = None
        
        # Display image info
        print(f"\n📸 Image {current_index + 1}/{len(unlabeled_images)}: {img_path.name}")
        
        while True:
            # Create a copy for drawing
            display_image = image.copy()
            
            # Draw rectangle if we have points
            if start_point and end_point:
                # Draw the main rectangle
                cv2.rectangle(display_image, start_point, end_point, (0, 255, 0), 2)
                
                # Draw corner handles for adjustment
                corners = [
                    (start_point[0], start_point[1]),  # Top-left
                    (end_point[0], start_point[1]),    # Top-right
                    (start_point[0], end_point[1]),    # Bottom-left
                    (end_point[0], end_point[1])       # Bottom-right
                ]
                
                for corner in corners:
                    cv2.circle(display_image, corner, 5, (255, 0, 0), -1)
                
                # Calculate and display coordinates
                h, w = image.shape[:2]
                x1, y1 = min(start_point[0], end_point[0]), min(start_point[1], end_point[1])
                x2, y2 = max(start_point[0], end_point[0]), max(start_point[1], end_point[1])
                
                # Convert to YOLO format (center_x, center_y, width, height) - normalized
                center_x = (x1 + x2) / 2 / w
                center_y = (y1 + y2) / 2 / h
                width = (x2 - x1) / w
                height = (y2 - y1) / h
                
                # Display coordinates
                cv2.putText(display_image, f"Phone: {center_x:.3f}, {center_y:.3f}, {width:.3f}, {height:.3f}", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Add instructions overlay
            h, w = image.shape[:2]
            cv2.putText(display_image, f"Image {current_index + 1}/{len(unlabeled_images)}", (10, h - 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(display_image, "Draw rectangle around phone", (10, h - 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(display_image, "s=Save, n=Next, p=Prev, r=Reset, q=Quit", (10, h - 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Show image
            cv2.imshow('Advanced Phone Labeling', display_image)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                cv2.destroyAllWindows()
                print("\n👋 Labeling stopped by user")
                return
            elif key == ord('s'):
                if start_point and end_point:
                    # Save label
                    label_path = labels_dir / f"{img_path.stem}.txt"
                    with open(label_path, 'w') as f:
                        f.write(f"0 {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}\n")
                    print(f"✅ Saved label: {label_path.name}")
                    break
                else:
                    print("⚠️  Please draw a rectangle first!")
            elif key == ord('n'):
                print(f"⏭️  Next image")
                break
            elif key == ord('p'):
                if current_index > 0:
                    current_index -= 2  # Go back one more since we'll increment
                    print(f"⏮️  Previous image")
                    break
                else:
                    print("⚠️  Already at first image")
            elif key == ord('r'):
                start_point = None
                end_point = None
                print("🔄 Reset box")
        
        current_index += 1
    
    cv2.destroyAllWindows()
    
    # Count labeled images
    labeled_count = len([f for f in os.listdir(labels_dir) if f.endswith('.txt')])
    print(f"\n🎉 Labeling complete!")
    print(f"📊 Labeled {labeled_count} images")
    print(f"📁 Labels saved to: {labels_dir}")

if __name__ == "__main__":
    advanced_labeling() 