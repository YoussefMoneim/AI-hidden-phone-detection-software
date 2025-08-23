"""
Universal Camera Adapter Module
Supports RTSP, USB, and ONVIF cameras
"""

import cv2
import numpy as np
from typing import Optional, Dict, Any
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

class CameraAdapterBase(ABC):
    """Base class for camera adapters"""
    
    @abstractmethod
    def start(self) -> bool:
        """Start the camera stream"""
        pass
    
    @abstractmethod
    def stop(self):
        """Stop the camera stream"""
        pass
    
    @abstractmethod
    def get_frame(self) -> Optional[np.ndarray]:
        """Get the current frame from the camera"""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if camera is connected and working"""
        pass

class USBCameraAdapter(CameraAdapterBase):
    """USB camera adapter"""
    
    def __init__(self, camera_index: int = 0, resolution: tuple = (640, 480)):
        self.camera_index = camera_index
        self.resolution = resolution
        self.cap = None
        self.is_running = False
    
    def start(self) -> bool:
        """Start USB camera"""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                logger.error(f"Failed to open USB camera {self.camera_index}")
                return False
            
            # Set resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            
            self.is_running = True
            logger.info(f"USB camera {self.camera_index} started")
            return True
            
        except Exception as e:
            logger.error(f"Error starting USB camera: {e}")
            return False
    
    def stop(self):
        """Stop USB camera"""
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        logger.info(f"USB camera {self.camera_index} stopped")
    
    def get_frame(self) -> Optional[np.ndarray]:
        """Get frame from USB camera"""
        if not self.is_running or not self.cap:
            return None
        
        try:
            ret, frame = self.cap.read()
            if ret:
                return frame
            else:
                return None
        except Exception as e:
            logger.error(f"Error reading USB camera frame: {e}")
            return None
    
    def is_connected(self) -> bool:
        """Check if USB camera is connected"""
        return self.is_running and self.cap and self.cap.isOpened()

class RTSPCameraAdapter(CameraAdapterBase):
    """RTSP camera adapter"""
    
    def __init__(self, rtsp_url: str, username: str = None, password: str = None):
        self.rtsp_url = rtsp_url
        self.username = username
        self.password = password
        self.cap = None
        self.is_running = False
    
    def start(self) -> bool:
        """Start RTSP camera"""
        try:
            # Build URL with credentials if provided
            if self.username and self.password:
                url = self.rtsp_url.replace("rtsp://", f"rtsp://{self.username}:{self.password}@")
            else:
                url = self.rtsp_url
            
            self.cap = cv2.VideoCapture(url)
            if not self.cap.isOpened():
                logger.error(f"Failed to open RTSP camera: {self.rtsp_url}")
                return False
            
            self.is_running = True
            logger.info(f"RTSP camera started: {self.rtsp_url}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting RTSP camera: {e}")
            return False
    
    def stop(self):
        """Stop RTSP camera"""
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        logger.info(f"RTSP camera stopped: {self.rtsp_url}")
    
    def get_frame(self) -> Optional[np.ndarray]:
        """Get frame from RTSP camera"""
        if not self.is_running or not self.cap:
            return None
        
        try:
            ret, frame = self.cap.read()
            if ret:
                return frame
            else:
                return None
        except Exception as e:
            logger.error(f"Error reading RTSP camera frame: {e}")
            return None
    
    def is_connected(self) -> bool:
        """Check if RTSP camera is connected"""
        return self.is_running and self.cap and self.cap.isOpened()

class ONVIFCameraAdapter(CameraAdapterBase):
    """ONVIF camera adapter (simplified implementation)"""
    
    def __init__(self, ip_address: str, port: int = 80, username: str = None, password: str = None):
        self.ip_address = ip_address
        self.port = port
        self.username = username
        self.password = password
        self.cap = None
        self.is_running = False
    
    def start(self) -> bool:
        """Start ONVIF camera (using RTSP stream)"""
        try:
            # For now, use RTSP stream from ONVIF camera
            rtsp_url = f"rtsp://{self.ip_address}:{self.port}/stream1"
            if self.username and self.password:
                rtsp_url = f"rtsp://{self.username}:{self.password}@{self.ip_address}:{self.port}/stream1"
            
            self.cap = cv2.VideoCapture(rtsp_url)
            if not self.cap.isOpened():
                logger.error(f"Failed to open ONVIF camera: {self.ip_address}")
                return False
            
            self.is_running = True
            logger.info(f"ONVIF camera started: {self.ip_address}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting ONVIF camera: {e}")
            return False
    
    def stop(self):
        """Stop ONVIF camera"""
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        logger.info(f"ONVIF camera stopped: {self.ip_address}")
    
    def get_frame(self) -> Optional[np.ndarray]:
        """Get frame from ONVIF camera"""
        if not self.is_running or not self.cap:
            return None
        
        try:
            ret, frame = self.cap.read()
            if ret:
                return frame
            else:
                return None
        except Exception as e:
            logger.error(f"Error reading ONVIF camera frame: {e}")
            return None
    
    def is_connected(self) -> bool:
        """Check if ONVIF camera is connected"""
        return self.is_running and self.cap and self.cap.isOpened()

class CameraFactory:
    """Factory for creating camera adapters"""
    
    @staticmethod
    def create_camera_adapter(source: str) -> CameraAdapterBase:
        """Create appropriate camera adapter based on source string"""
        
        # USB camera (e.g., "0", "1", "2")
        if source.isdigit():
            return USBCameraAdapter(int(source))
        
        # RTSP camera
        elif source.startswith("rtsp://"):
            return RTSPCameraAdapter(source)
        
        # ONVIF camera (IP address)
        elif source.replace(".", "").replace(":", "").isdigit():
            # Parse IP:port format
            if ":" in source:
                ip, port = source.split(":")
                return ONVIFCameraAdapter(ip, int(port))
            else:
                return ONVIFCameraAdapter(source)
        
        # Default to USB camera 0
        else:
            logger.warning(f"Unknown camera source format: {source}, defaulting to USB camera 0")
            return USBCameraAdapter(0) 