#!/usr/bin/env python3
"""
Quick Phone Labeling Tool
Fast labeling for your phone images
"""
import cv2
import os
from pathlib import Path
import numpy as np

def quick_labeling():
    print("📱 Quick Phone Labeling Tool")
    print("=" * 50)
    print("Instructions:")
    print("1. Click and drag to draw rectangle around phone")
    print("2. Drag blue corner handles to adjust box")
    print("3. Press 's' to save label")
    print("4. Press 'n' for next image")
    print("5. Press 'p' for previous image")
    print("6. Press 'q' to quit")
    print("7. Press 'r' to reset current box")
    print("⚠️ Draw only ONE box per phone!")
    print("💡 Click blue corners to adjust box after drawing")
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
    
    print(f"📸 Found {len(all_images)} images to label")
    
    # Create labels directory
    labels_dir = Path.home() / "Desktop" / "last_night_labels"
    labels_dir.mkdir(exist_ok=True)
    
    # Check which images are already labeled
    labeled_images = set()
    for label_file in labels_dir.glob("*.txt"):
        labeled_images.add(label_file.stem)
    
    # Filter to only unlabeled images
    unlabeled_images = [img for img in all_images if img.stem not in labeled_images]
    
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
    
    cv2.namedWindow('Quick Labeling')
    cv2.setMouseCallback('Quick Labeling', mouse_callback)
    
    while current_index < len(unlabeled_images):
        img_path = unlabeled_images[current_index]
        
        # Load image
        image = cv2.imread(str(img_path))
        if image is None:
            current_index += 1
            continue
        
        # Reset drawing state
        drawing = False
        adjusting = False
        start_point = None
        end_point = None
        selected_corner = None
        
        # Display image
        display_image = image.copy()
        
        # Add info with semi-transparent background boxes for readability
        # Create semi-transparent overlay
        overlay = display_image.copy()
        cv2.rectangle(overlay, (5, 5), (400, 140), (0, 0, 0), -1)
        cv2.rectangle(overlay, (5, 5), (400, 140), (255, 255, 255), 2)
        
        # Blend with original image (70% opacity)
        alpha = 0.7
        display_image = cv2.addWeighted(overlay, alpha, display_image, 1 - alpha, 0)
        
        cv2.putText(display_image, f"Image {current_index + 1}/{len(unlabeled_images)}", (15, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(display_image, "Draw ONE box around phone", (15, 55), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(display_image, "s: save | n: next | p: prev", (15, 80), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(display_image, "r: reset | q: quit", (15, 105), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        while True:
            draw_image = display_image.copy()
            
            if start_point and end_point:
                cv2.rectangle(draw_image, start_point, end_point, (0, 255, 0), 2)
                
                # Draw corner handles for adjustment
                corners = [
                    (start_point[0], start_point[1]),  # Top-left
                    (end_point[0], start_point[1]),    # Top-right
                    (start_point[0], end_point[1]),    # Bottom-left
                    (end_point[0], end_point[1])       # Bottom-right
                ]
                
                for corner in corners:
                    cv2.circle(draw_image, corner, 5, (255, 0, 0), -1)
                
                # Calculate and display coordinates
                h, w = image.shape[:2]
                x1, y1 = min(start_point[0], end_point[0]), min(start_point[1], end_point[1])
                x2, y2 = max(start_point[0], end_point[0]), max(start_point[1], end_point[1])
                
                center_x = (x1 + x2) / 2 / w
                center_y = (y1 + y2) / 2 / h
                width = (x2 - x1) / w
                height = (y2 - y1) / h
                
                # Display coordinates in a readable box
                coord_text = f"Phone: {center_x:.3f}, {center_y:.3f}, {width:.3f}, {height:.3f}"
                
                # Create semi-transparent coordinate box
                coord_overlay = draw_image.copy()
                cv2.rectangle(coord_overlay, (5, h - 50), (400, h - 10), (0, 0, 0), -1)
                cv2.rectangle(coord_overlay, (5, h - 50), (400, h - 10), (255, 255, 255), 2)
                
                # Blend with original image (70% opacity)
                alpha = 0.7
                draw_image = cv2.addWeighted(coord_overlay, alpha, draw_image, 1 - alpha, 0)
                
                cv2.putText(draw_image, coord_text, (15, h - 25), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            cv2.imshow('Quick Labeling', draw_image)
            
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
                    print(f"✅ Saved label: {img_path.name}")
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
    print(f"📊 Total labeled: {labeled_count}")

if __name__ == "__main__":
    quick_labeling() 