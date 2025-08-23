"""
Real-time Detection Pipeline
Connects camera adapters to detection engine for live processing
"""

import asyncio
import cv2
import numpy as np
from typing import Dict, List, Optional, Callable
import logging
from datetime import datetime
import json
from dataclasses import dataclass, asdict

from src.camera_adapter import CameraFactory, CameraAdapterBase
from src.detection_engine import AdvancedDetectionEngine, DetectionResult
from src.image_storage import detection_image_storage
from src.database import DatabaseManager, get_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class PipelineConfig:
    """Configuration for the detection pipeline"""
    detection_interval: float = 0.1  # Detection frequency in seconds
    max_cameras: int = 10
    enable_behavioral_analysis: bool = True
    save_detections: bool = True
    alert_threshold: float = 0.7

@dataclass
class CameraStream:
    """Represents a camera stream in the pipeline"""
    camera_id: str
    name: str
    adapter: CameraAdapterBase
    is_active: bool = True
    last_detection: Optional[datetime] = None
    detection_count: int = 0

class RealTimeDetectionPipeline:
    """
    Real-time detection pipeline that processes multiple camera streams
    """
    
    def __init__(self, config: PipelineConfig = None):
        self.config = config or PipelineConfig()
        self.detection_engine = AdvancedDetectionEngine()
        self.cameras: Dict[str, CameraStream] = {}
        self.is_running = False
        self.detection_callbacks: List[Callable] = []
        self.alert_callbacks: List[Callable] = []
        self.monitoring_config: Dict = {}  # Store monitoring configuration
        
    async def add_camera(self, camera_id: str, name: str, source: str) -> bool:
        """Add a camera to the detection pipeline"""
        try:
            # Create camera adapter
            adapter = CameraFactory.create_camera_adapter(source)
            
            # Create camera stream
            camera_stream = CameraStream(
                camera_id=camera_id,
                name=name,
                adapter=adapter
            )
            
            # Start the camera
            adapter.start()
            
            # Add to pipeline
            self.cameras[camera_id] = camera_stream
            
            logger.info(f"Camera '{name}' (ID: {camera_id}) added to pipeline")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add camera {camera_id}: {e}")
            return False
    
    async def remove_camera(self, camera_id: str) -> bool:
        """Remove a camera from the detection pipeline"""
        if camera_id not in self.cameras:
            return False
        
        try:
            camera_stream = self.cameras[camera_id]
            camera_stream.adapter.stop()
            camera_stream.is_active = False
            del self.cameras[camera_id]
            
            logger.info(f"Camera {camera_id} removed from pipeline")
            return True
            
        except Exception as e:
            logger.error(f"Failed to remove camera {camera_id}: {e}")
            return False
    
    async def start_pipeline(self):
        """Start the real-time detection pipeline"""
        if self.is_running:
            logger.warning("Pipeline is already running")
            return
        
        self.is_running = True
        logger.info("Starting real-time detection pipeline")
        
        # Start detection tasks for all cameras
        detection_tasks = []
        for camera_id in self.cameras:
            task = asyncio.create_task(self._detection_loop(camera_id))
            detection_tasks.append(task)
        
        # Wait for all tasks to complete
        await asyncio.gather(*detection_tasks, return_exceptions=True)
    
    async def stop_pipeline(self):
        """Stop the real-time detection pipeline"""
        self.is_running = False
        logger.info("Stopping real-time detection pipeline")
        
        # Stop all cameras
        for camera_stream in self.cameras.values():
            camera_stream.adapter.stop()
            camera_stream.is_active = False
    
    async def _detection_loop(self, camera_id: str):
        """Main detection loop for a single camera"""
        camera_stream = self.cameras[camera_id]
        
        while self.is_running and camera_stream.is_active:
            try:
                # Get frame from camera
                frame = camera_stream.adapter.get_frame()
                
                if frame is not None:
                    # Run detection
                    detections = await self.detection_engine.detect_objects(
                        frame, camera_id, camera_stream.detection_count
                    )
                    
                    # Process detections
                    if detections:
                        await self._process_detections(camera_id, detections, frame)
                        camera_stream.detection_count += 1
                        camera_stream.last_detection = datetime.now()
                
                # Wait for next detection cycle
                await asyncio.sleep(self.config.detection_interval)
                
            except Exception as e:
                logger.error(f"Error in detection loop for camera {camera_id}: {e}")
                await asyncio.sleep(1)  # Wait before retrying
    
    async def _process_detections(self, camera_id: str, detections: List[DetectionResult], frame: np.ndarray):
        """Process detection results and trigger callbacks"""
        try:
            # Filter high-confidence detections
            high_risk_detections = [
                d for d in detections 
                if d.confidence >= self.config.alert_threshold
            ]
            
            # Trigger detection callbacks
            for callback in self.detection_callbacks:
                try:
                    await callback(camera_id, detections, frame)
                except Exception as e:
                    logger.error(f"Error in detection callback: {e}")
            
            # Trigger alert callbacks for high-risk detections
            if high_risk_detections:
                for callback in self.alert_callbacks:
                    try:
                        await callback(camera_id, high_risk_detections, frame)
                    except Exception as e:
                        logger.error(f"Error in alert callback: {e}")
            
            # Log detections if enabled
            if self.config.save_detections:
                await self._log_detections(camera_id, detections, frame)
                
        except Exception as e:
            logger.error(f"Error processing detections for camera {camera_id}: {e}")
    
    async def _log_detections(self, camera_id: str, detections: List[DetectionResult], frame: np.ndarray = None):
        """Log detection results and save images"""
        db = next(get_db())
        image_path = None
        if frame is not None and detections:
            # Save detection image with bounding boxes
            image_path = detection_image_storage.save_detection_image(frame, detections, camera_id, detections[0].timestamp)
        for detection in detections:
            DatabaseManager.log_detection(
                db=db,
                camera_id=camera_id,
                class_name=detection.class_name,
                confidence=detection.confidence,
                bbox=detection.bbox,
                risk_level=detection.risk_level,
                behavioral_score=detection.behavioral_score,
                frame_id=0,
                image_path=image_path
            )
    
    def add_detection_callback(self, callback: Callable):
        """Add a callback function for all detections"""
        self.detection_callbacks.append(callback)
    
    def add_alert_callback(self, callback: Callable):
        """Add a callback function for high-risk detections"""
        self.alert_callbacks.append(callback)
    
    def get_camera_status(self) -> Dict:
        """Get status of all cameras in the pipeline"""
        status = {}
        for camera_id, camera_stream in self.cameras.items():
            status[camera_id] = {
                "name": camera_stream.name,
                "is_active": camera_stream.is_active,
                "last_detection": camera_stream.last_detection.isoformat() if camera_stream.last_detection else None,
                "detection_count": camera_stream.detection_count
            }
        return status
    
    def get_risk_assessment(self, camera_id: str) -> Dict:
        """Get risk assessment for a specific camera"""
        return self.detection_engine.get_risk_assessment(camera_id)

# Example callback functions
async def detection_logger(camera_id: str, detections: List[DetectionResult], frame: np.ndarray):
    """Example callback to log all detections"""
    logger.info(f"Camera {camera_id}: {len(detections)} detections")

async def alert_notifier(camera_id: str, high_risk_detections: List[DetectionResult], frame: np.ndarray):
    """Example callback to handle high-risk detections"""
    for detection in high_risk_detections:
        logger.warning(f"ALERT: Camera {camera_id} - {detection.class_name} detected with {detection.confidence:.2f} confidence")
        # TODO: Send email, SMS, or webhook notification 