"""
Database models and configuration for the AI Camera Detection SaaS Platform
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime
import os
from typing import Optional

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ai_detection.db")

# Create engine
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

class User(Base):
    """User model for multi-tenant SaaS"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="user")  # admin, user, proctor
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    last_login = Column(DateTime)
    
    # Relationships
    organization = relationship("Organization", back_populates="users")
    cameras = relationship("Camera", back_populates="owner")
    audit_logs = relationship("AuditLog", back_populates="user")

class Organization(Base):
    """Organization model for multi-tenant support"""
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    domain = Column(String, unique=True, index=True)
    subscription_plan = Column(String, default="basic")  # basic, pro, enterprise
    max_cameras = Column(Integer, default=5)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    users = relationship("User", back_populates="organization")
    cameras = relationship("Camera", back_populates="organization")

class Camera(Base):
    """Camera configuration model"""
    __tablename__ = "cameras"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    source = Column(String)  # RTSP URL, USB index, etc.
    location = Column(String)
    description = Column(Text)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    owner_id = Column(Integer, ForeignKey("users.id"))
    is_active = Column(Boolean, default=True)
    detection_enabled = Column(Boolean, default=True)
    alert_threshold = Column(Float, default=0.7)
    created_at = Column(DateTime, default=func.now())
    last_activity = Column(DateTime)
    
    # Relationships
    organization = relationship("Organization", back_populates="cameras")
    owner = relationship("User", back_populates="cameras")
    detections = relationship("Detection", back_populates="camera")

class Detection(Base):
    """Detection event model"""
    __tablename__ = "detections"
    
    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(Integer, ForeignKey("cameras.id"))
    class_name = Column(String, index=True)  # phone, laptop, etc.
    confidence = Column(Float)
    bbox = Column(JSON)  # [x1, y1, x2, y2]
    risk_level = Column(String)  # low, medium, high
    behavioral_score = Column(Float)
    timestamp = Column(DateTime, default=func.now())
    frame_id = Column(Integer)
    image_path = Column(String)  # Path to saved detection image
    
    # Relationships
    camera = relationship("Camera", back_populates="detections")

class Alert(Base):
    """High-risk detection alert model"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    detection_id = Column(Integer, ForeignKey("detections.id"))
    camera_id = Column(Integer, ForeignKey("cameras.id"))
    alert_type = Column(String)  # phone_detected, suspicious_behavior, etc.
    severity = Column(String)  # low, medium, high, critical
    message = Column(Text)
    is_resolved = Column(Boolean, default=False)
    resolved_by = Column(Integer, ForeignKey("users.id"))
    resolved_at = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    detection = relationship("Detection")
    camera = relationship("Camera")
    resolver = relationship("User")

class AuditLog(Base):
    """Audit trail for compliance"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String)  # login, view_detection, modify_camera, etc.
    resource_type = Column(String)  # camera, detection, user, etc.
    resource_id = Column(Integer)
    ip_address = Column(String)
    user_agent = Column(String)
    details = Column(JSON)
    timestamp = Column(DateTime, default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")

class SystemConfig(Base):
    """System configuration model"""
    __tablename__ = "system_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    value = Column(JSON)
    description = Column(Text)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

# Database session dependency
def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Database initialization
def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

# Database utilities
class DatabaseManager:
    """Database management utilities"""
    
    @staticmethod
    def create_organization(db, name: str, domain: str, subscription_plan: str = "basic"):
        """Create a new organization"""
        org = Organization(
            name=name,
            domain=domain,
            subscription_plan=subscription_plan
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        return org
    
    @staticmethod
    def create_user(db, username: str, email: str, hashed_password: str, 
                   full_name: str, organization_id: int, role: str = "user"):
        """Create a new user"""
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            organization_id=organization_id,
            role=role
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def create_camera(db, name: str, source: str, organization_id: int, 
                     owner_id: int, location: str = None, description: str = None):
        """Create a new camera"""
        camera = Camera(
            name=name,
            source=source,
            organization_id=organization_id,
            owner_id=owner_id,
            location=location,
            description=description
        )
        db.add(camera)
        db.commit()
        db.refresh(camera)
        return camera
    
    @staticmethod
    def log_detection(db, camera_id: int, class_name: str, confidence: float, 
                     bbox: list, risk_level: str, behavioral_score: float = 0.0, frame_id: int = 0, image_path: str = None):
        """Log a detection event"""
        detection = Detection(
            camera_id=camera_id,
            class_name=class_name,
            confidence=confidence,
            bbox=bbox,
            risk_level=risk_level,
            behavioral_score=behavioral_score,
            frame_id=frame_id,
            image_path=image_path
        )
        db.add(detection)
        db.commit()
        db.refresh(detection)
        return detection
    
    @staticmethod
    def create_alert(db, detection_id: int, camera_id: int, alert_type: str, 
                    severity: str, message: str):
        """Create a new alert"""
        alert = Alert(
            detection_id=detection_id,
            camera_id=camera_id,
            alert_type=alert_type,
            severity=severity,
            message=message
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        return alert
    
    @staticmethod
    def log_audit(db, user_id: int, action: str, resource_type: str, 
                  resource_id: int, ip_address: str, user_agent: str, details: dict = None):
        """Log an audit event"""
        audit = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details or {}
        )
        db.add(audit)
        db.commit()
        db.refresh(audit)
        return audit
    
    @staticmethod
    def get_detection_stats(db, organization_id: int, start_date: datetime = None, end_date: datetime = None):
        """Get detection statistics for an organization"""
        query = db.query(Detection).join(Camera).filter(Camera.organization_id == organization_id)
        
        if start_date:
            query = query.filter(Detection.timestamp >= start_date)
        if end_date:
            query = query.filter(Detection.timestamp <= end_date)
        
        detections = query.all()
        
        stats = {
            "total_detections": len(detections),
            "by_class": {},
            "by_risk_level": {},
            "by_camera": {}
        }
        
        for detection in detections:
            # Count by class
            stats["by_class"][detection.class_name] = stats["by_class"].get(detection.class_name, 0) + 1
            
            # Count by risk level
            stats["by_risk_level"][detection.risk_level] = stats["by_risk_level"].get(detection.risk_level, 0) + 1
            
            # Count by camera
            stats["by_camera"][detection.camera_id] = stats["by_camera"].get(detection.camera_id, 0) + 1
        
        return stats 