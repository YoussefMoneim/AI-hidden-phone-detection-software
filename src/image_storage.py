import cv2
import numpy as np
import os
from datetime import datetime
from typing import List

class DetectionImageStorage:
    def __init__(self, storage_dir: str = "detection_images"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)
    
    def save_detection_image(self, frame: np.ndarray, detections: List, camera_id: str, timestamp: datetime) -> str:
        annotated_frame = frame.copy()
        for detection in detections:
            x1, y1, x2, y2 = detection.bbox
            class_name = detection.class_name
            confidence = detection.confidence
            color = (0, 0, 255) if detection.risk_level == "high" else (0, 255, 0)
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            label = f"{class_name} ({confidence:.2f})"
            cv2.putText(annotated_frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        filename = f"{camera_id}_{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        image_path = os.path.join(self.storage_dir, filename)
        cv2.imwrite(image_path, annotated_frame)
        return image_path

detection_image_storage = DetectionImageStorage() 