"""
Privacy Protection Module for ExamGuard AI
Handles face blurring and privacy features to protect student privacy
"""

import cv2
import numpy as np
import logging
from typing import Tuple, List, Optional
import sys
import os

# Add project root to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import settings

logger = logging.getLogger(__name__)

class PrivacyProtection:
    """Privacy protection system for face blurring and data protection"""
    
    def __init__(self):
        self.face_cascade = None
        self.enable_face_blurring = settings.ENABLE_FACE_BLURRING
        self.face_blur_strength = settings.FACE_BLUR_STRENGTH
        self.face_detection_confidence = settings.FACE_DETECTION_CONFIDENCE
        
        # Performance optimizations - balanced for reliability
        self.frame_skip = 2  # Process every 2nd frame (was 3)
        self.frame_counter = 0
        self.last_face_boxes = []  # Cache face locations
        self.cache_frames = 3  # Use cached faces for 3 frames (was 5)
        self.missed_frames = 0  # Track missed detections
        self.adaptive_detection = True  # Increase detection frequency if faces moving
        
        if self.enable_face_blurring:
            self._initialize_face_detection()
    
    def _initialize_face_detection(self):
        """Initialize OpenCV face detection"""
        try:
            # Load OpenCV's pre-trained face detection model
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                logger.error("Failed to load face cascade classifier")
                self.enable_face_blurring = False
            else:
                logger.info("Face detection initialized for privacy protection")
                
        except Exception as e:
            logger.error(f"Failed to initialize face detection: {e}")
            self.enable_face_blurring = False
    
    def blur_faces(self, frame: np.ndarray) -> np.ndarray:
        """
        Blur all faces in the frame to protect privacy (optimized for reliability)
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Frame with faces blurred
        """
        if not self.enable_face_blurring or self.face_cascade is None:
            return frame
        
        try:
            self.frame_counter += 1
            
            # Adaptive detection: if we detected faces recently, check more frequently
            should_detect = False
            if self.frame_counter % self.frame_skip == 0:
                should_detect = True
            elif self.last_face_boxes and self.frame_counter % 1 == 0:  # Check every frame if faces were recently detected
                should_detect = True
            elif self.missed_frames > 2:  # Force detection if we've missed too many frames
                should_detect = True
                self.missed_frames = 0
            
            if should_detect:
                # Detect faces on current frame
                face_boxes = self.detect_faces(frame)
                if face_boxes:
                    self.last_face_boxes = face_boxes
                    self.frame_counter = 0  # Reset counter when faces found
                    self.missed_frames = 0
                else:
                    # No faces detected, but keep previous ones for a few frames
                    if self.frame_counter > self.cache_frames:
                        self.last_face_boxes = []
                        self.missed_frames += 1
            else:
                # Use cached face locations
                face_boxes = self.last_face_boxes
                
                # Clear cache after a few frames if no new detection
                if self.frame_counter > self.cache_frames:
                    self.last_face_boxes = []
                    self.missed_frames += 1
            
            # Blur each detected face
            for (x, y, w, h) in face_boxes:
                # Extract face region
                face_roi = frame[y:y+h, x:x+w]
                
                # Apply Gaussian blur
                blurred_face = cv2.GaussianBlur(
                    face_roi, 
                    (self.face_blur_strength, self.face_blur_strength), 
                    30
                )
                
                # Replace face region with blurred version
                frame[y:y+h, x:x+w] = blurred_face
                
                logger.debug(f"Blurred face at coordinates: ({x}, {y}, {w}, {h})")
            
            return frame
            
        except Exception as e:
            logger.error(f"Error in face blurring: {e}")
            return frame
    
    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in frame and return bounding boxes
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            List of face bounding boxes (x, y, width, height)
        """
        if not self.enable_face_blurring or self.face_cascade is None:
            return []
        
        try:
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            # Convert to list of tuples
            face_boxes = [(x, y, w, h) for (x, y, w, h) in faces]
            
            return face_boxes
            
        except Exception as e:
            logger.error(f"Error in face detection: {e}")
            return []
    
    def add_privacy_overlay(self, frame: np.ndarray) -> np.ndarray:
        """
        Add privacy status overlay to frame
        
        Args:
            frame: Input frame
            
        Returns:
            Frame with privacy overlay
        """
        try:
            # Create overlay text
            privacy_text = "PRIVACY MODE: ON - FACES BLURRED"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.7
            thickness = 2
            
            # Get text size
            (text_width, text_height), baseline = cv2.getTextSize(
                privacy_text, font, font_scale, thickness
            )
            
            # Position text in top-left corner
            x = 10
            y = text_height + 20
            
            # Draw background rectangle
            cv2.rectangle(
                frame, 
                (x - 5, y - text_height - 5), 
                (x + text_width + 5, y + 5), 
                (0, 0, 0), 
                -1
            )
            
            # Draw text
            cv2.putText(
                frame, 
                privacy_text, 
                (x, y), 
                font, 
                font_scale, 
                (0, 255, 0), 
                thickness
            )
            
            return frame
            
        except Exception as e:
            logger.error(f"Error adding privacy overlay: {e}")
            return frame
    
    def is_privacy_enabled(self) -> bool:
        """Check if privacy protection is enabled"""
        return self.enable_face_blurring
    
    def get_privacy_status(self) -> dict:
        """Get privacy protection status"""
        return {
            "face_blurring_enabled": self.enable_face_blurring,
            "face_blur_strength": self.face_blur_strength,
            "face_detection_confidence": self.face_detection_confidence,
            "store_faces": settings.STORE_FACES,
            "show_faces_in_dashboard": settings.SHOW_FACES_IN_DASHBOARD
        } 