#!/usr/bin/env python3
"""
Data Augmentation for Phone Detection Dataset
Creates variations of images to improve model robustness
"""

import cv2
import numpy as np
from pathlib import Path
import random
import logging
from typing import List, Tuple
import albumentations as A
from PIL import Image, ImageEnhance, ImageFilter
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataAugmentor:
    """Data augmentation for object detection datasets"""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create output subdirectories
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "labels").mkdir(exist_ok=True)
        
        # Augmentation configurations
        self.augmentations = self._create_augmentations()
        
    def _create_augmentations(self) -> List[A.Compose]:
        """Create different augmentation pipelines"""
        
        # Basic augmentations (safe for object detection)
        basic_aug = A.Compose([
            A.RandomBrightnessContrast(p=0.5, brightness_limit=0.2, contrast_limit=0.2),
            A.HueSaturationValue(p=0.5, hue_shift_limit=20, sat_shift_limit=30, val_shift_limit=20),
            A.GaussNoise(p=0.3, var_limit=(10.0, 50.0)),
            A.Blur(p=0.3, blur_limit=3),
        ], bbox_params=A.BboxParams(format='yolo', label_fields=['class_labels']))
        
        # Geometric augmentations (more aggressive)
        geometric_aug = A.Compose([
            A.Rotate(p=0.7, limit=15, border_mode=cv2.BORDER_CONSTANT),
            A.HorizontalFlip(p=0.5),
            A.VerticalFlip(p=0.3),
            A.ShiftScaleRotate(p=0.5, shift_limit=0.1, scale_limit=0.1, rotate_limit=10),
            A.Perspective(p=0.3, scale=(0.05, 0.1)),
        ], bbox_params=A.BboxParams(format='yolo', label_fields=['class_labels']))
        
        # Lighting variations (for different exam environments)
        lighting_aug = A.Compose([
            A.RandomBrightnessContrast(p=0.8, brightness_limit=0.3, contrast_limit=0.3),
            A.CLAHE(p=0.5, clip_limit=2.0, tile_grid_size=(8, 8)),
            A.RandomGamma(p=0.5, gamma_limit=(80, 120)),
            A.RandomShadow(p=0.3, shadow_roi=(0, 0.5, 1, 1), num_shadows_lower=1, num_shadows_upper=2),
        ], bbox_params=A.BboxParams(format='yolo', label_fields=['class_labels']))
        
        # Occlusion augmentations (realistic scenarios)
        occlusion_aug = A.Compose([
            A.CoarseDropout(p=0.3, max_holes=3, max_height=50, max_width=50),
            A.RandomRain(p=0.2, slant_lower=-10, slant_upper=10, drop_length=20, drop_width=1, drop_color=(200, 200, 200)),
            A.RandomSunFlare(p=0.2, flare_roi=(0, 0, 1, 0.5), angle_lower=0, angle_upper=1, num_flare_circles_lower=6, num_flare_circles_upper=10),
        ], bbox_params=A.BboxParams(format='yolo', label_fields=['class_labels']))
        
        return [basic_aug, geometric_aug, lighting_aug, occlusion_aug]
    
    def load_yolo_labels(self, label_path: Path) -> Tuple[List[List[float]], List[int]]:
        """Load YOLO format labels"""
        bboxes = []
        class_labels = []
        
        if label_path.exists():
            with open(label_path, 'r') as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) == 5:
                        class_id = int(parts[0])
                        x_center, y_center, width, height = map(float, parts[1:5])
                        bboxes.append([x_center, y_center, width, height])
                        class_labels.append(class_id)
        
        return bboxes, class_labels
    
    def save_yolo_labels(self, bboxes: List[List[float]], class_labels: List[int], output_path: Path):
        """Save labels in YOLO format"""
        with open(output_path, 'w') as f:
            for bbox, class_id in zip(bboxes, class_labels):
                f.write(f"{class_id} {' '.join(map(str, bbox))}\n")
    
    def augment_image(self, image_path: Path, label_path: Path, augmentations_per_image: int = 3):
        """Augment a single image with its labels"""
        try:
            # Load image
            image = cv2.imread(str(image_path))
            if image is None:
                logger.warning(f"Could not load image: {image_path}")
                return 0
            
            # Load labels
            bboxes, class_labels = self.load_yolo_labels(label_path)
            
            if not bboxes:
                logger.warning(f"No labels found for: {image_path}")
                return 0
            
            # Apply each augmentation
            augmented_count = 0
            for i, aug in enumerate(self.augmentations):
                try:
                    # Apply augmentation
                    augmented = aug(image=image, bboxes=bboxes, class_labels=class_labels)
                    
                    if augmented['bboxes']:  # Only save if bounding boxes are still valid
                        # Save augmented image
                        aug_image_name = f"{image_path.stem}_aug{i}_{augmented_count}.jpg"
                        aug_image_path = self.output_dir / "images" / aug_image_name
                        cv2.imwrite(str(aug_image_path), augmented['image'])
                        
                        # Save augmented labels
                        aug_label_name = f"{image_path.stem}_aug{i}_{augmented_count}.txt"
                        aug_label_path = self.output_dir / "labels" / aug_label_name
                        self.save_yolo_labels(augmented['bboxes'], augmented['class_labels'], aug_label_path)
                        
                        augmented_count += 1
                        
                except Exception as e:
                    logger.warning(f"Error applying augmentation {i} to {image_path}: {e}")
                    continue
            
            return augmented_count
            
        except Exception as e:
            logger.error(f"Error augmenting {image_path}: {e}")
            return 0
    
    def augment_dataset(self, augmentations_per_image: int = 3):
        """Augment entire dataset"""
        logger.info("Starting dataset augmentation...")
        
        # Find all images
        image_files = list(self.input_dir.rglob("*.jpg")) + list(self.input_dir.rglob("*.png"))
        
        if not image_files:
            logger.error(f"No images found in {self.input_dir}")
            return
        
        logger.info(f"Found {len(image_files)} images to augment")
        
        total_augmented = 0
        for i, image_path in enumerate(image_files):
            # Find corresponding label file
            label_path = image_path.parent.parent / "labels" / f"{image_path.stem}.txt"
            
            if not label_path.exists():
                # Try alternative label path
                label_path = image_path.parent / "labels" / f"{image_path.stem}.txt"
            
            # Copy original image and label
            orig_image_dest = self.output_dir / "images" / image_path.name
            orig_label_dest = self.output_dir / "labels" / f"{image_path.stem}.txt"
            
            if not orig_image_dest.exists():
                shutil.copy2(image_path, orig_image_dest)
            
            if label_path.exists() and not orig_label_dest.exists():
                shutil.copy2(label_path, orig_label_dest)
            
            # Augment image
            if label_path.exists():
                augmented_count = self.augment_image(image_path, label_path, augmentations_per_image)
                total_augmented += augmented_count
            
            # Progress update
            if (i + 1) % 10 == 0:
                logger.info(f"Processed {i + 1}/{len(image_files)} images")
        
        logger.info(f"Augmentation complete! Created {total_augmented} additional images")
        
        # Create dataset.yaml
        self.create_dataset_yaml()
    
    def create_dataset_yaml(self):
        """Create dataset.yaml file for YOLOv8 training"""
        dataset_config = {
            "path": str(self.output_dir.absolute()),
            "train": "images",
            "val": "images",
            "test": "images",
            "nc": 3,  # phone, watch, calculator
            "names": ["phone", "watch", "calculator"]
        }
        
        yaml_path = self.output_dir / "dataset.yaml"
        with open(yaml_path, 'w') as f:
            import yaml
            yaml.dump(dataset_config, f, default_flow_style=False)
        
        logger.info(f"Created dataset.yaml at {yaml_path}")

class SimpleAugmentor:
    """Simple augmentation using PIL for basic transformations"""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def simple_augment(self, image_path: Path, augmentations_per_image: int = 2):
        """Apply simple augmentations using PIL"""
        try:
            # Load image
            image = Image.open(image_path)
            
            augmented_count = 0
            
            # Rotation augmentations
            for angle in [90, 180, 270]:
                rotated = image.rotate(angle, expand=True)
                aug_name = f"{image_path.stem}_rot{angle}.jpg"
                aug_path = self.output_dir / aug_name
                rotated.save(aug_path)
                augmented_count += 1
            
            # Brightness variations
            for factor in [0.7, 1.3]:
                enhancer = ImageEnhance.Brightness(image)
                brightened = enhancer.enhance(factor)
                aug_name = f"{image_path.stem}_bright{factor}.jpg"
                aug_path = self.output_dir / aug_name
                brightened.save(aug_path)
                augmented_count += 1
            
            # Contrast variations
            for factor in [0.8, 1.2]:
                enhancer = ImageEnhance.Contrast(image)
                contrasted = enhancer.enhance(factor)
                aug_name = f"{image_path.stem}_contrast{factor}.jpg"
                aug_path = self.output_dir / aug_name
                contrasted.save(aug_path)
                augmented_count += 1
            
            return augmented_count
            
        except Exception as e:
            logger.error(f"Error in simple augmentation of {image_path}: {e}")
            return 0

def main():
    """Main augmentation function"""
    print("🔄 Data Augmentation for Phone Detection")
    print("=" * 50)
    
    # Check if albumentations is available
    try:
        import albumentations
        use_albumentations = True
    except ImportError:
        print("⚠️ Albumentations not found. Installing...")
        os.system("pip install albumentations")
        use_albumentations = True
    
    # Get input directory
    input_dir = input("Enter input dataset directory (default: dataset_openimages): ").strip()
    if not input_dir:
        input_dir = "dataset_openimages"
    
    if not Path(input_dir).exists():
        print(f"❌ Directory {input_dir} not found!")
        return
    
    # Get output directory
    output_dir = input("Enter output directory (default: dataset_augmented): ").strip()
    if not output_dir:
        output_dir = "dataset_augmented"
    
    # Choose augmentation type
    print("\nChoose augmentation type:")
    print("1. Advanced (with Albumentations - recommended)")
    print("2. Simple (with PIL - basic)")
    
    choice = input("Enter your choice (1-2): ").strip()
    
    if choice == "1" and use_albumentations:
        print("\n🔄 Using advanced augmentation...")
        augmentor = DataAugmentor(input_dir, output_dir)
        
        # Get number of augmentations per image
        augs_per_image = input("Augmentations per image (default 3): ").strip()
        augs_per_image = int(augs_per_image) if augs_per_image.isdigit() else 3
        
        augmentor.augment_dataset(augs_per_image)
        
    else:
        print("\n🔄 Using simple augmentation...")
        augmentor = SimpleAugmentor(input_dir, output_dir)
        
        # Process all images
        image_files = list(Path(input_dir).rglob("*.jpg")) + list(Path(input_dir).rglob("*.png"))
        total_augmented = 0
        
        for i, image_path in enumerate(image_files):
            augmented = augmentor.simple_augment(image_path)
            total_augmented += augmented
            
            if (i + 1) % 10 == 0:
                print(f"Processed {i + 1}/{len(image_files)} images")
        
        print(f"✅ Created {total_augmented} augmented images")
    
    print(f"\n📊 Augmentation Summary:")
    print(f"Input: {input_dir}")
    print(f"Output: {output_dir}")
    print(f"Check the output directory for augmented images!")

if __name__ == "__main__":
    main() 