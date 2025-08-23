#!/usr/bin/env python3
"""
Enhanced Training Script for Universal Phone Detection
Multi-scale training with advanced augmentation for far detection
"""

import os
import yaml
from pathlib import Path
from ultralytics import YOLO
import logging
import argparse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedTrainer:
    """Enhanced trainer for universal phone detection"""
    
    def __init__(self, dataset_path: str, model_size: str = "m"):
        self.dataset_path = Path(dataset_path)
        self.model_size = model_size
        self.base_model = f"yolov8{model_size}.pt"
        
    def train_multiscale(self):
        """Train on multiple scales for better far detection"""
        logger.info("🎯 Starting multi-scale training...")
        
        # Load pre-trained model
        model = YOLO(self.base_model)
        
        # Multi-scale training configuration
        training_config = {
            'data': str(self.dataset_path / 'dataset.yaml'),
            'epochs': 200,
            'imgsz': 1280,  # Higher resolution for far detection
            'batch': 8,     # Reduced batch size for higher resolution
            'patience': 30,
            'save': True,
            'save_period': 25,
            'cache': True,
            'device': 0,
            'workers': 4,
            
            # Transfer learning
            'pretrained': True,
            'freeze': [0, 1, 2],  # Freeze early layers
            
            # Optimization
            'optimizer': 'AdamW',
            'lr0': 0.001,
            'lrf': 0.01,
            'momentum': 0.937,
            'weight_decay': 0.0005,
            'warmup_epochs': 3,
            
            # Enhanced augmentation for far detection
            'hsv_h': 0.015,
            'hsv_s': 0.7,
            'hsv_v': 0.4,
            'translate': 0.1,
            'scale': 0.5,
            'fliplr': 0.5,
            'mosaic': 1.0,
            'mixup': 0.1,
            
            # Far detection specific augmentations
            'perspective': 0.2,  # More perspective change
            'blur': 0.1,         # Distance blur
            'degrees': 5.0,      # Slight rotation
            
            # Loss weights
            'box': 7.5,
            'cls': 0.5,
            'dfl': 1.5,
            
            # Validation
            'val': True,
            'plots': True,
            'conf': 0.001,
            'iou': 0.6,
            
            # Logging
            'project': 'enhanced_phone_detection',
            'name': 'multiscale_training',
            'exist_ok': True,
            'verbose': True,
            'seed': 42,
            'single_cls': True,
            'amp': True
        }
        
        # Start training
        logger.info("🔥 Starting enhanced training...")
        results = model.train(**training_config)
        
        logger.info("✅ Multi-scale training complete!")
        return results
    
    def train_curriculum(self):
        """Curriculum learning: easy to hard"""
        logger.info("📚 Starting curriculum learning...")
        
        model = YOLO(self.base_model)
        
        # Stage 1: Easy examples (close-up phones)
        logger.info("Stage 1: Training on easy examples...")
        stage1_config = {
            'data': str(self.dataset_path / 'dataset.yaml'),
            'epochs': 50,
            'imgsz': 640,
            'batch': 16,
            'patience': 15,
            'name': 'curriculum_stage1',
            'project': 'enhanced_phone_detection',
            'exist_ok': True,
        }
        
        results1 = model.train(**stage1_config)
        
        # Stage 2: Medium difficulty (medium distance)
        logger.info("Stage 2: Training on medium difficulty...")
        stage2_config = {
            'data': str(self.dataset_path / 'dataset.yaml'),
            'epochs': 50,
            'imgsz': 960,
            'batch': 12,
            'patience': 15,
            'name': 'curriculum_stage2',
            'project': 'enhanced_phone_detection',
            'exist_ok': True,
        }
        
        results2 = model.train(**stage2_config)
        
        # Stage 3: Hard examples (far distance)
        logger.info("Stage 3: Training on hard examples...")
        stage3_config = {
            'data': str(self.dataset_path / 'dataset.yaml'),
            'epochs': 100,
            'imgsz': 1280,
            'batch': 8,
            'patience': 20,
            'name': 'curriculum_stage3',
            'project': 'enhanced_phone_detection',
            'exist_ok': True,
        }
        
        results3 = model.train(**stage3_config)
        
        logger.info("✅ Curriculum learning complete!")
        return results3

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Enhanced Phone Detection Training")
    parser.add_argument("--dataset", default="enhanced_dataset", help="Dataset path")
    parser.add_argument("--model", default="m", choices=["n", "s", "m", "l", "x"], help="Model size")
    parser.add_argument("--method", default="multiscale", choices=["multiscale", "curriculum"], help="Training method")
    
    args = parser.parse_args()
    
    print("🚀 Enhanced Phone Detection Training")
    print("=" * 50)
    print(f"📁 Dataset: {args.dataset}")
    print(f"🤖 Model: YOLOv8{args.model}")
    print(f"🎯 Method: {args.method}")
    print("-" * 50)
    
    # Initialize trainer
    trainer = EnhancedTrainer(args.dataset, args.model)
    
    # Train based on method
    if args.method == "multiscale":
        results = trainer.train_multiscale()
    else:
        results = trainer.train_curriculum()
    
    print("\n✅ Training complete!")
    print(f"📊 Results saved in: runs/enhanced_phone_detection/")
    print(f"🎯 Best model: runs/enhanced_phone_detection/weights/best.pt")

if __name__ == "__main__":
    main() 