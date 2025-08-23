#!/usr/bin/env python3
"""
Automated Data Collection for Phone Detection Improvement
Downloads and organizes images for phones, watches, and calculators from Open Images Dataset
"""

import os
import requests
import json
import csv
from pathlib import Path
import shutil
from typing import List, Dict, Tuple
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OpenImagesDataCollector:
    """Collects images from Open Images Dataset"""
    
    def __init__(self, output_dir: str = "dataset"):
        self.output_dir = Path(output_dir)
        self.images_dir = self.output_dir / "images"
        self.labels_dir = self.output_dir / "labels"
        self.metadata_dir = self.output_dir / "metadata"
        
        # Create directories
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.labels_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        
        # Open Images class mappings
        self.class_mappings = {
            "phone": {
                "open_images_class": "Mobile phone",
                "class_id": 0,
                "search_terms": ["mobile phone", "cell phone", "smartphone", "phone"]
            },
            "watch": {
                "open_images_class": "Watch",
                "class_id": 1,
                "search_terms": ["watch", "wristwatch", "smartwatch", "apple watch"]
            },
            "calculator": {
                "open_images_class": "Calculator",
                "class_id": 2,
                "search_terms": ["calculator", "scientific calculator", "graphing calculator"]
            }
        }
        
        # Open Images API endpoints
        self.base_url = "https://storage.googleapis.com/openimages/v6"
        
    def download_class_list(self) -> Dict[str, List[str]]:
        """Download class list from Open Images"""
        logger.info("Downloading Open Images class list...")
        
        try:
            # Download class descriptions
            class_descriptions_url = f"{self.base_url}/oidv6-class-descriptions.csv"
            response = requests.get(class_descriptions_url)
            response.raise_for_status()
            
            class_data = {}
            csv_reader = csv.reader(response.text.splitlines())
            for row in csv_reader:
                if len(row) >= 2:
                    class_id, class_name = row[0], row[1]
                    class_data[class_name] = class_id
            
            logger.info(f"Downloaded {len(class_data)} classes")
            return class_data
            
        except Exception as e:
            logger.error(f"Error downloading class list: {e}")
            return {}
    
    def get_image_ids_for_class(self, class_name: str, max_images: int = 500) -> List[str]:
        """Get image IDs for a specific class"""
        logger.info(f"Getting image IDs for class: {class_name}")
        
        try:
            # Download image IDs for the class
            train_annotations_url = f"{self.base_url}/oidv6-train-annotations-bbox.csv"
            response = requests.get(train_annotations_url)
            response.raise_for_status()
            
            image_ids = set()
            csv_reader = csv.reader(response.text.splitlines())
            
            for row in csv_reader:
                if len(row) >= 2 and row[1] == class_name:
                    image_id = row[0]
                    image_ids.add(image_id)
                    if len(image_ids) >= max_images:
                        break
            
            logger.info(f"Found {len(image_ids)} images for {class_name}")
            return list(image_ids)
            
        except Exception as e:
            logger.error(f"Error getting image IDs for {class_name}: {e}")
            return []
    
    def download_image(self, image_id: str, class_name: str) -> bool:
        """Download a single image"""
        try:
            # Open Images image URL format
            image_url = f"https://storage.googleapis.com/openimages/v6/train/{image_id}.jpg"
            
            # Download image
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            
            # Save image
            image_path = self.images_dir / f"{image_id}_{class_name}.jpg"
            with open(image_path, 'wb') as f:
                f.write(response.content)
            
            return True
            
        except Exception as e:
            logger.warning(f"Failed to download {image_id}: {e}")
            return False
    
    def download_images_for_class(self, class_name: str, max_images: int = 200) -> int:
        """Download images for a specific class"""
        logger.info(f"Downloading images for {class_name}...")
        
        # Get image IDs
        image_ids = self.get_image_ids_for_class(class_name, max_images)
        
        if not image_ids:
            logger.warning(f"No images found for {class_name}")
            return 0
        
        # Download images in parallel
        successful_downloads = 0
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_image = {
                executor.submit(self.download_image, image_id, class_name): image_id 
                for image_id in image_ids
            }
            
            for future in as_completed(future_to_image):
                image_id = future_to_image[future]
                try:
                    if future.result():
                        successful_downloads += 1
                except Exception as e:
                    logger.warning(f"Error downloading {image_id}: {e}")
        
        logger.info(f"Downloaded {successful_downloads}/{len(image_ids)} images for {class_name}")
        return successful_downloads
    
    def create_dataset_structure(self):
        """Create the dataset structure for training"""
        logger.info("Creating dataset structure...")
        
        # Create train/val/test splits
        for split in ["train", "val", "test"]:
            (self.output_dir / split / "images").mkdir(parents=True, exist_ok=True)
            (self.output_dir / split / "labels").mkdir(parents=True, exist_ok=True)
        
        # Create dataset.yaml for YOLOv8
        dataset_config = {
            "path": str(self.output_dir.absolute()),
            "train": "train/images",
            "val": "val/images", 
            "test": "test/images",
            "nc": len(self.class_mappings),
            "names": list(self.class_mappings.keys())
        }
        
        with open(self.output_dir / "dataset.yaml", 'w') as f:
            import yaml
            yaml.dump(dataset_config, f, default_flow_style=False)
        
        logger.info("Dataset structure created")
    
    def collect_all_data(self, images_per_class: int = 200):
        """Collect data for all classes"""
        logger.info("Starting data collection for all classes...")
        
        total_downloaded = 0
        for class_name, class_info in self.class_mappings.items():
            logger.info(f"Processing class: {class_name}")
            
            # Download images
            downloaded = self.download_images_for_class(
                class_info["open_images_class"], 
                images_per_class
            )
            total_downloaded += downloaded
            
            # Small delay to be respectful to the server
            time.sleep(1)
        
        logger.info(f"Total images downloaded: {total_downloaded}")
        
        # Create dataset structure
        self.create_dataset_structure()
        
        return total_downloaded

class RoboflowDataCollector:
    """Alternative data collector using Roboflow Universe"""
    
    def __init__(self, output_dir: str = "dataset_roboflow"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def download_from_roboflow(self, dataset_url: str):
        """Download dataset from Roboflow Universe"""
        logger.info(f"Downloading dataset from Roboflow: {dataset_url}")
        
        try:
            # This would require Roboflow API key
            # For now, provide instructions
            logger.info("To download from Roboflow Universe:")
            logger.info("1. Go to roboflow.com/universe")
            logger.info("2. Search for 'phone detection', 'calculator', 'watch'")
            logger.info("3. Download datasets in YOLOv8 format")
            logger.info("4. Extract to this directory")
            
        except Exception as e:
            logger.error(f"Error downloading from Roboflow: {e}")

def main():
    """Main data collection function"""
    print("📱 Automated Data Collection for Phone Detection")
    print("=" * 50)
    
    # Choose data source
    print("Choose data source:")
    print("1. Open Images Dataset (free, large dataset)")
    print("2. Roboflow Universe (curated datasets)")
    print("3. Both")
    
    choice = input("Enter your choice (1-3): ").strip()
    
    if choice in ["1", "3"]:
        print("\n🔍 Collecting from Open Images Dataset...")
        collector = OpenImagesDataCollector("dataset_openimages")
        
        # Ask for number of images per class
        images_per_class = input("Images per class (default 200): ").strip()
        images_per_class = int(images_per_class) if images_per_class.isdigit() else 200
        
        # Start collection
        total_images = collector.collect_all_data(images_per_class)
        print(f"✅ Downloaded {total_images} images from Open Images")
    
    if choice in ["2", "3"]:
        print("\n🔍 Collecting from Roboflow Universe...")
        roboflow_collector = RoboflowDataCollector("dataset_roboflow")
        roboflow_collector.download_from_roboflow("")
    
    print("\n📊 Data Collection Summary:")
    print("=" * 50)
    
    if choice in ["1", "3"]:
        openimages_dir = Path("dataset_openimages")
        if openimages_dir.exists():
            image_count = len(list(openimages_dir.rglob("*.jpg")))
            print(f"Open Images: {image_count} images")
    
    if choice in ["2", "3"]:
        roboflow_dir = Path("dataset_roboflow")
        if roboflow_dir.exists():
            image_count = len(list(roboflow_dir.rglob("*.jpg")))
            print(f"Roboflow: {image_count} images")
    
    print("\n🎯 Next Steps:")
    print("1. Review downloaded images")
    print("2. Run data augmentation script")
    print("3. Start training with improved dataset")
    print("4. Test the new model")

if __name__ == "__main__":
    main() 