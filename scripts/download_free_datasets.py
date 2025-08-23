#!/usr/bin/env python3
"""
Download Free Phone Detection Datasets
Downloads diverse phone images from multiple free sources
"""

import os
import requests
import zipfile
import pandas as pd
from pathlib import Path
import subprocess
import logging
from tqdm import tqdm

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DatasetDownloader:
    """Download free phone detection datasets"""
    
    def __init__(self, output_dir: str = "enhanced_dataset"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "labels").mkdir(exist_ok=True)
        
    def download_openimages_phones(self):
        """Download phone images from Open Images dataset"""
        logger.info("📥 Downloading Open Images phone dataset...")
        
        try:
            # Download annotation files
            urls = [
                "https://storage.googleapis.com/openimages/v6/oidv6-train-images-with-labels.csv",
                "https://storage.googleapis.com/openimages/v6/oidv6-train-annotations-bbox.csv",
                "https://storage.googleapis.com/openimages/v6/oidv6-class-descriptions.csv"
            ]
            
            for url in urls:
                filename = url.split('/')[-1]
                logger.info(f"Downloading {filename}...")
                
                response = requests.get(url, stream=True)
                response.raise_for_status()
                
                with open(filename, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
            
            # Filter for phone images
            logger.info("Filtering phone images...")
            
            # Read class descriptions
            classes_df = pd.read_csv('oidv6-class-descriptions.csv', header=None, names=['class_id', 'class_name'])
            phone_class_ids = classes_df[classes_df['class_name'].str.contains('Mobile phone|Cell phone|Smartphone', case=False, na=False)]['class_id'].tolist()
            
            # Read annotations
            annotations_df = pd.read_csv('oidv6-train-annotations-bbox.csv')
            phone_annotations = annotations_df[annotations_df['LabelName'].isin(phone_class_ids)]
            
            # Read image metadata
            images_df = pd.read_csv('oidv6-train-images-with-labels.csv')
            phone_images = images_df[images_df['ImageID'].isin(phone_annotations['ImageID'].unique())]
            
            logger.info(f"Found {len(phone_images)} phone images")
            
            # Download images (sample first 1000 for speed)
            sample_images = phone_images.head(1000)
            
            for idx, row in tqdm(sample_images.iterrows(), total=len(sample_images)):
                image_id = row['ImageID']
                image_url = f"https://storage.googleapis.com/openimages/v6/train/{image_id}.jpg"
                
                try:
                    response = requests.get(image_url, timeout=10)
                    if response.status_code == 200:
                        image_path = self.output_dir / "images" / f"{image_id}.jpg"
                        with open(image_path, 'wb') as f:
                            f.write(response.content)
                except Exception as e:
                    logger.warning(f"Failed to download {image_id}: {e}")
                    continue
            
            logger.info("✅ Open Images download complete")
            
        except Exception as e:
            logger.error(f"Error downloading Open Images: {e}")
    
    def download_roboflow_datasets(self):
        """Download phone detection datasets from Roboflow Universe"""
        logger.info("📥 Downloading Roboflow phone datasets...")
        
        # Roboflow datasets to download
        datasets = [
            "phone-detection-1",  # Example dataset name
            "mobile-phone-detection",
            "smartphone-detection"
        ]
        
        for dataset in datasets:
            try:
                # Use roboflow CLI to download
                cmd = f"roboflow download {dataset} --format yolov8"
                subprocess.run(cmd, shell=True, check=True)
                logger.info(f"Downloaded {dataset}")
            except Exception as e:
                logger.warning(f"Failed to download {dataset}: {e}")
                continue
    
    def download_kaggle_datasets(self):
        """Download phone detection datasets from Kaggle"""
        logger.info("📥 Downloading Kaggle phone datasets...")
        
        # Kaggle datasets to download
        datasets = [
            "username/phone-detection-dataset",
            "username/mobile-phone-detection",
            "username/smartphone-detection-yolo"
        ]
        
        for dataset in datasets:
            try:
                cmd = f"kaggle datasets download -d {dataset} --unzip"
                subprocess.run(cmd, shell=True, check=True)
                logger.info(f"Downloaded {dataset}")
            except Exception as e:
                logger.warning(f"Failed to download {dataset}: {e}")
                continue
    
    def create_synthetic_phones(self):
        """Create synthetic phone images for training"""
        logger.info("🎨 Creating synthetic phone images...")
        
        try:
            import cv2
            import numpy as np
            from PIL import Image, ImageDraw, ImageFont
            
            # Create phone templates
            phone_templates = [
                {"name": "iphone", "width": 80, "height": 160, "color": (50, 50, 50)},
                {"name": "samsung", "width": 85, "height": 165, "color": (30, 30, 30)},
                {"name": "huawei", "width": 82, "height": 162, "color": (40, 40, 40)},
            ]
            
            # Background templates
            backgrounds = [
                "classroom", "office", "home", "library", "cafe"
            ]
            
            synthetic_count = 0
            
            for bg in backgrounds:
                for phone in phone_templates:
                    for i in range(50):  # 50 images per phone type per background
                        # Create background
                        bg_img = np.ones((640, 640, 3), dtype=np.uint8) * 200
                        
                        # Add some variation to background
                        if bg == "classroom":
                            bg_img = np.ones((640, 640, 3), dtype=np.uint8) * 180
                        elif bg == "office":
                            bg_img = np.ones((640, 640, 3), dtype=np.uint8) * 220
                        elif bg == "home":
                            bg_img = np.ones((640, 640, 3), dtype=np.uint8) * 160
                        
                        # Create phone
                        phone_img = np.ones((phone["height"], phone["width"], 3), dtype=np.uint8) * phone["color"]
                        
                        # Add phone to background at random position
                        x = np.random.randint(50, 590 - phone["width"])
                        y = np.random.randint(50, 590 - phone["height"])
                        
                        bg_img[y:y+phone["height"], x:x+phone["width"]] = phone_img
                        
                        # Save image
                        image_name = f"synthetic_{phone['name']}_{bg}_{i:03d}.jpg"
                        image_path = self.output_dir / "images" / image_name
                        cv2.imwrite(str(image_path), bg_img)
                        
                        # Create YOLO label
                        # Convert to YOLO format (normalized coordinates)
                        x_center = (x + phone["width"]/2) / 640
                        y_center = (y + phone["height"]/2) / 640
                        width = phone["width"] / 640
                        height = phone["height"] / 640
                        
                        label_name = f"synthetic_{phone['name']}_{bg}_{i:03d}.txt"
                        label_path = self.output_dir / "labels" / label_name
                        
                        with open(label_path, 'w') as f:
                            f.write(f"0 {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
                        
                        synthetic_count += 1
            
            logger.info(f"✅ Created {synthetic_count} synthetic phone images")
            
        except Exception as e:
            logger.error(f"Error creating synthetic images: {e}")
    
    def organize_dataset(self):
        """Organize downloaded datasets into YOLO format"""
        logger.info("📁 Organizing dataset...")
        
        # Create train/val split
        train_dir = self.output_dir / "train"
        val_dir = self.output_dir / "val"
        
        train_dir.mkdir(exist_ok=True)
        val_dir.mkdir(exist_ok=True)
        (train_dir / "images").mkdir(exist_ok=True)
        (train_dir / "labels").mkdir(exist_ok=True)
        (val_dir / "images").mkdir(exist_ok=True)
        (val_dir / "labels").mkdir(exist_ok=True)
        
        # Get all images
        image_files = list((self.output_dir / "images").glob("*.jpg"))
        
        # Split 80/20
        split_idx = int(len(image_files) * 0.8)
        train_images = image_files[:split_idx]
        val_images = image_files[split_idx:]
        
        # Move files
        for img_path in train_images:
            # Move image
            new_img_path = train_dir / "images" / img_path.name
            img_path.rename(new_img_path)
            
            # Move label if exists
            label_path = self.output_dir / "labels" / f"{img_path.stem}.txt"
            if label_path.exists():
                new_label_path = train_dir / "labels" / f"{img_path.stem}.txt"
                label_path.rename(new_label_path)
        
        for img_path in val_images:
            # Move image
            new_img_path = val_dir / "images" / img_path.name
            img_path.rename(new_img_path)
            
            # Move label if exists
            label_path = self.output_dir / "labels" / f"{img_path.stem}.txt"
            if label_path.exists():
                new_label_path = val_dir / "labels" / f"{img_path.stem}.txt"
                label_path.rename(new_label_path)
        
        # Create dataset.yaml
        dataset_config = {
            "path": str(self.output_dir.absolute()),
            "train": "train/images",
            "val": "val/images",
            "nc": 1,  # phone class
            "names": ["phone"]
        }
        
        yaml_path = self.output_dir / "dataset.yaml"
        with open(yaml_path, 'w') as f:
            import yaml
            yaml.dump(dataset_config, f, default_flow_style=False)
        
        logger.info(f"✅ Dataset organized: {len(train_images)} train, {len(val_images)} val")
        logger.info(f"📄 Dataset config: {yaml_path}")

def main():
    """Main function"""
    print("🚀 Free Dataset Downloader for Phone Detection")
    print("=" * 50)
    
    # Initialize downloader
    downloader = DatasetDownloader()
    
    # Download datasets
    print("\n1. Downloading Open Images dataset...")
    downloader.download_openimages_phones()
    
    print("\n2. Creating synthetic phone images...")
    downloader.create_synthetic_phones()
    
    print("\n3. Organizing dataset...")
    downloader.organize_dataset()
    
    print("\n✅ Dataset download complete!")
    print(f"📁 Dataset location: {downloader.output_dir}")
    print(f"📄 Configuration: {downloader.output_dir}/dataset.yaml")

if __name__ == "__main__":
    main()
