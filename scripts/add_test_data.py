#!/usr/bin/env python3
"""
Add Test Data Script
Adds sample data to the database for dashboard testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.database import get_db, DatabaseManager, User, Camera, Detection, Alert, Organization
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

def add_test_data():
    """Add test data to the database"""
    db = next(get_db())
    
    try:
        # Create organization if it doesn't exist
        org = db.query(Organization).first()
        if not org:
            org = DatabaseManager.create_organization(
                db=db,
                name="Test University",
                domain="test.edu"
            )
            print(f"Created organization: {org.name}")
        
        # Create admin user if it doesn't exist
        admin_user = db.query(User).filter(User.role == "admin").first()
        if not admin_user:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            hashed_password = pwd_context.hash("admin123")
            
            admin_user = DatabaseManager.create_user(
                db=db,
                username="admin",
                email="admin@test.edu",
                hashed_password=hashed_password,
                full_name="Admin User",
                organization_id=org.id,
                role="admin"
            )
            print(f"Created admin user: {admin_user.username}")
        
        # Create test cameras
        camera_data = [
            {"name": "Main Hall Camera 1", "location": "Main Exam Hall", "source": "0"},
            {"name": "Main Hall Camera 2", "location": "Main Exam Hall", "source": "1"},
            {"name": "Science Lab Camera", "location": "Science Lab", "source": "2"},
            {"name": "Library Camera", "location": "Library", "source": "3"},
        ]
        
        cameras = []
        for cam_data in camera_data:
            camera = db.query(Camera).filter(Camera.name == cam_data["name"]).first()
            if not camera:
                camera = DatabaseManager.create_camera(
                    db=db,
                    name=cam_data["name"],
                    source=cam_data["source"],
                    organization_id=org.id,
                    owner_id=admin_user.id,
                    location=cam_data["location"],
                    description=f"Test camera for {cam_data['location']}"
                )
                cameras.append(camera)
                print(f"Created camera: {camera.name}")
            else:
                cameras.append(camera)
        
        # Add test detections for the last 7 days
        detection_classes = ["cell phone", "laptop", "remote", "tv"]
        risk_levels = ["high", "medium", "low"]
        
        for i in range(7):
            date = datetime.now() - timedelta(days=i)
            
            # Add 5-15 detections per day
            num_detections = random.randint(5, 15)
            
            for j in range(num_detections):
                camera = random.choice(cameras)
                class_name = random.choice(detection_classes)
                risk_level = random.choice(risk_levels)
                confidence = random.uniform(0.6, 0.95)
                
                # Random time during the day
                hour = random.randint(8, 18)  # 8 AM to 6 PM
                minute = random.randint(0, 59)
                detection_time = date.replace(hour=hour, minute=minute)
                
                detection = Detection(
                    camera_id=camera.id,
                    class_name=class_name,
                    confidence=confidence,
                    bbox=[random.randint(100, 500), random.randint(100, 300), 
                          random.randint(600, 800), random.randint(400, 600)],
                    risk_level=risk_level,
                    behavioral_score=random.uniform(0.5, 1.0),
                    timestamp=detection_time
                )
                db.add(detection)
        
        # Add test alerts
        alert_types = ["phone_detected", "laptop_detected", "suspicious_activity"]
        severities = ["high", "medium", "low"]
        
        for i in range(10):
            camera = random.choice(cameras)
            alert_type = random.choice(alert_types)
            severity = random.choice(severities)
            
            # Random time in the last 3 days
            alert_time = datetime.now() - timedelta(
                days=random.randint(0, 3),
                hours=random.randint(0, 24),
                minutes=random.randint(0, 60)
            )
            
            alert = Alert(
                camera_id=camera.id,
                alert_type=alert_type,
                severity=severity,
                message=f"{alert_type.replace('_', ' ').title()} detected on {camera.name}",
                is_resolved=random.choice([True, False]),
                created_at=alert_time
            )
            db.add(alert)
        
        db.commit()
        print("✅ Test data added successfully!")
        print(f"📊 Added detections for the last 7 days")
        print(f"📹 Created {len(cameras)} test cameras")
        print(f"🚨 Added 10 test alerts")
        print(f"👤 Admin user: admin / admin123")
        
    except Exception as e:
        print(f"❌ Error adding test data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_test_data() 