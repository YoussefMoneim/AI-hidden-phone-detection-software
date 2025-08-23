from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional, Dict
import asyncio
import logging
from datetime import datetime, timedelta

from src.detection_pipeline import RealTimeDetectionPipeline, PipelineConfig, detection_logger, alert_notifier
from src.database import get_db, DatabaseManager, User, Camera, Detection, Alert, Organization, AuditLog
from src.dashboard import dashboard_router
from sqlalchemy.orm import Session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Camera Detection SaaS Platform")

# Allow CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include dashboard router
app.include_router(dashboard_router)

# Global pipeline instance
pipeline = RealTimeDetectionPipeline()
pipeline_task = None

# Serve detection images
app.mount("/detection_images", StaticFiles(directory="detection_images"), name="detection_images")

# --- Models ---
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str
    role: str = "user"

class UserLogin(BaseModel):
    username: str
    password: str

class CameraRegistration(BaseModel):
    name: str
    source: str  # RTSP/ONVIF/USB identifier
    location: Optional[str] = None
    description: Optional[str] = None

class DetectionRequest(BaseModel):
    camera_id: str

class PipelineConfigRequest(BaseModel):
    detection_interval: Optional[float] = 0.1
    max_cameras: Optional[int] = 10
    enable_behavioral_analysis: Optional[bool] = True
    save_detections: Optional[bool] = True
    alert_threshold: Optional[float] = 0.7

class MonitoringConfig(BaseModel):
    cameras: List[str]
    startTime: str
    endTime: str
    dateRange: str
    fromDate: Optional[str] = None
    toDate: Optional[str] = None
    alerts: dict
    alertMethods: dict
    confidenceThreshold: float
    alertFrequency: str

class AnalyticsRequest(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    organization_id: Optional[int] = None

# --- Startup and Shutdown Events ---
@app.on_event("startup")
async def startup_event():
    """Initialize the detection pipeline on startup"""
    global pipeline
    # Add default callbacks
    pipeline.add_detection_callback(detection_logger)
    pipeline.add_alert_callback(alert_notifier)
    logger.info("Detection pipeline initialized")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up the detection pipeline on shutdown"""
    global pipeline, pipeline_task
    if pipeline_task:
        pipeline_task.cancel()
    await pipeline.stop_pipeline()
    logger.info("Detection pipeline stopped")

# --- Authentication Endpoints ---
@app.post("/auth/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.username == user.username).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        # Create organization for new user (simplified - in production, handle differently)
        org = db.query(Organization).first()
        if not org:
            org = DatabaseManager.create_organization(db, "Default Organization", "default.com")
        
        # Hash password
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        hashed_password = pwd_context.hash(user.password)
        
        # Create user
        new_user = DatabaseManager.create_user(
            db=db,
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
            full_name=user.full_name,
            organization_id=org.id,
            role=user.role
        )
        
        return {"message": "User registered successfully", "user_id": new_user.id}
        
    except Exception as e:
        logger.error(f"Error registering user: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/login")
def login(user: UserLogin, request: Request, db: Session = Depends(get_db)):
    """Authenticate user and return token"""
    try:
        # Find user
        db_user = db.query(User).filter(User.username == user.username).first()
        if not db_user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Verify password
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        if not pwd_context.verify(user.password, db_user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Update last login
        db_user.last_login = datetime.now()
        db.commit()
        
        # Log audit event
        DatabaseManager.log_audit(
            db=db,
            user_id=db_user.id,
            action="login",
            resource_type="user",
            resource_id=db_user.id,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent", ""),
            details={"session_id": f"session_{db_user.id}_{datetime.now().timestamp()}"}
        )
        
        # Return user info (in production, return JWT token)
        return {
            "access_token": f"fake-jwt-token-{db_user.id}",
            "token_type": "bearer",
            "user": {
                "id": db_user.id,
                "username": db_user.username,
                "email": db_user.email,
                "full_name": db_user.full_name,
                "role": db_user.role,
                "organization_id": db_user.organization_id
            }
        }
        
    except Exception as e:
        logger.error(f"Error during login: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# --- Camera Management Endpoints ---
@app.post("/cameras/register")
async def register_camera(camera: CameraRegistration, request: Request, db: Session = Depends(get_db)):
    """Register a new camera with the detection pipeline and database"""
    try:
        # Get user from token (simplified - in production, use proper JWT)
        # For now, use the first admin user
        user = db.query(User).filter(User.role == "admin").first()
        if not user:
            raise HTTPException(status_code=400, detail="No admin user found")
        
        # Create camera in database
        db_camera = DatabaseManager.create_camera(
            db=db,
            name=camera.name,
            source=camera.source,
            organization_id=user.organization_id,
            owner_id=user.id,
            location=camera.location,
            description=camera.description
        )
        
        # Add camera to pipeline
        success = await pipeline.add_camera(str(db_camera.id), camera.name, camera.source)
        
        if success:
            # Log audit event
            DatabaseManager.log_audit(
                db=db,
                user_id=user.id,
                action="register_camera",
                resource_type="camera",
                resource_id=db_camera.id,
                ip_address=request.client.host,
                user_agent=request.headers.get("user-agent", ""),
                details={"camera_name": camera.name, "source": camera.source}
            )
            
            return {
                "message": f"Camera '{camera.name}' registered successfully",
                "camera_id": db_camera.id,
                "camera": {
                    "id": db_camera.id,
                    "name": db_camera.name,
                    "source": db_camera.source,
                    "location": db_camera.location,
                    "description": db_camera.description
                }
            }
        else:
            # Rollback database if pipeline fails
            db.delete(db_camera)
            db.commit()
            raise HTTPException(status_code=400, detail="Failed to register camera")
            
    except Exception as e:
        logger.error(f"Error registering camera: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cameras")
def list_cameras(db: Session = Depends(get_db)):
    """Get list of all registered cameras from database"""
    try:
        cameras = db.query(Camera).all()
        camera_list = []
        
        for camera in cameras:
            # Get detection count for this camera
            detection_count = db.query(Detection).filter(Detection.camera_id == camera.id).count()
            
            # Get last detection
            last_detection = db.query(Detection).filter(Detection.camera_id == camera.id).order_by(Detection.timestamp.desc()).first()
            
            camera_list.append({
                "id": camera.id,
                "name": camera.name,
                "source": camera.source,
                "location": camera.location,
                "description": camera.description,
                "is_active": camera.is_active,
                "detection_enabled": camera.detection_enabled,
                "alert_threshold": camera.alert_threshold,
                "last_detection": last_detection.timestamp.isoformat() if last_detection else None,
                "detection_count": detection_count,
                "created_at": camera.created_at.isoformat()
            })
        
        return camera_list
        
    except Exception as e:
        logger.error(f"Error listing cameras: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/cameras/{camera_id}")
async def remove_camera(camera_id: int, request: Request, db: Session = Depends(get_db)):
    """Remove a camera from the detection pipeline and database"""
    try:
        # Get camera from database
        camera = db.query(Camera).filter(Camera.id == camera_id).first()
        if not camera:
            raise HTTPException(status_code=404, detail="Camera not found")
        
        # Remove from pipeline
        success = await pipeline.remove_camera(str(camera_id))
        
        if success:
            # Log audit event
            user = db.query(User).filter(User.role == "admin").first()
            if user:
                DatabaseManager.log_audit(
                    db=db,
                    user_id=user.id,
                    action="remove_camera",
                    resource_type="camera",
                    resource_id=camera_id,
                    ip_address=request.client.host,
                    user_agent=request.headers.get("user-agent", ""),
                    details={"camera_name": camera.name}
                )
            
            # Delete from database
            db.delete(camera)
            db.commit()
            
            return {"message": f"Camera {camera_id} removed successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to remove camera from pipeline")
            
    except Exception as e:
        logger.error(f"Error removing camera: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# --- Analytics Endpoints ---
@app.post("/analytics/detections")
def get_detection_analytics(request: AnalyticsRequest, db: Session = Depends(get_db)):
    """Get detection analytics and statistics"""
    try:
        # Get organization ID (simplified - in production, get from user token)
        org = db.query(Organization).first()
        if not org:
            raise HTTPException(status_code=404, detail="No organization found")
        
        # Get detection statistics
        stats = DatabaseManager.get_detection_stats(
            db=db,
            organization_id=org.id,
            start_date=request.start_date,
            end_date=request.end_date
        )
        
        # Get recent detections
        query = db.query(Detection).join(Camera).filter(Camera.organization_id == org.id)
        if request.start_date:
            query = query.filter(Detection.timestamp >= request.start_date)
        if request.end_date:
            query = query.filter(Detection.timestamp <= request.end_date)
        
        recent_detections = query.order_by(Detection.timestamp.desc()).limit(20).all()
        
        # Format recent detections
        detection_list = []
        for detection in recent_detections:
            detection_list.append({
                "id": detection.id,
                "camera_id": detection.camera_id,
                "class_name": detection.class_name,
                "confidence": detection.confidence,
                "risk_level": detection.risk_level,
                "timestamp": detection.timestamp.isoformat(),
                "behavioral_score": detection.behavioral_score
            })
        
        return {
            "statistics": stats,
            "recent_detections": detection_list,
            "period": {
                "start_date": request.start_date.isoformat() if request.start_date else None,
                "end_date": request.end_date.isoformat() if request.end_date else None
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/alerts")
def get_alerts(db: Session = Depends(get_db)):
    """Get recent alerts"""
    try:
        # Get organization ID
        org = db.query(Organization).first()
        if not org:
            raise HTTPException(status_code=404, detail="No organization found")
        
        # Get recent alerts
        alerts = db.query(Alert).join(Camera).filter(Camera.organization_id == org.id).order_by(Alert.created_at.desc()).limit(50).all()
        
        alert_list = []
        for alert in alerts:
            alert_list.append({
                "id": alert.id,
                "camera_id": alert.camera_id,
                "alert_type": alert.alert_type,
                "severity": alert.severity,
                "message": alert.message,
                "is_resolved": alert.is_resolved,
                "created_at": alert.created_at.isoformat(),
                "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None
            })
        
        return {"alerts": alert_list}
        
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# --- Pipeline Control Endpoints ---
@app.post("/pipeline/start")
async def start_pipeline(config: Optional[MonitoringConfig] = None, background_tasks: BackgroundTasks = None):
    """Start the real-time detection pipeline with optional configuration"""
    global pipeline_task
    
    if pipeline.is_running:
        return {"message": "Pipeline is already running"}
    
    try:
        # Apply configuration if provided
        if config:
            logger.info(f"Starting pipeline with configuration: {config}")
            
            # Update pipeline configuration
            pipeline.config.alert_threshold = config.confidenceThreshold / 100.0
            
            # Add selected cameras to pipeline
            for camera_id in config.cameras:
                # Get camera details from database
                db = next(get_db())
                camera = db.query(Camera).filter(Camera.id == int(camera_id)).first()
                if camera:
                    await pipeline.add_camera(str(camera.id), camera.name, camera.source)
                    logger.info(f"Added camera {camera.name} to pipeline")
            
            # Store configuration for later use
            pipeline.monitoring_config = {
                "start_time": config.startTime,
                "end_time": config.endTime,
                "date_range": config.dateRange,
                "from_date": config.fromDate,
                "to_date": config.toDate,
                "alerts": config.alerts,
                "alert_methods": config.alertMethods,
                "confidence_threshold": config.confidenceThreshold,
                "alert_frequency": config.alertFrequency
            }
            
            logger.info(f"Monitoring configuration applied: {pipeline.monitoring_config}")
        
        # Start pipeline in background
        pipeline_task = asyncio.create_task(pipeline.start_pipeline())
        return {"message": "Detection pipeline started successfully"}
    except Exception as e:
        logger.error(f"Error starting pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/pipeline/stop")
async def stop_pipeline():
    """Stop the real-time detection pipeline"""
    global pipeline_task
    
    try:
        await pipeline.stop_pipeline()
        if pipeline_task:
            pipeline_task.cancel()
            pipeline_task = None
        return {"message": "Detection pipeline stopped successfully"}
    except Exception as e:
        logger.error(f"Error stopping pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/pipeline/status")
def get_pipeline_status():
    """Get the current status of the detection pipeline"""
    return {
        "is_running": pipeline.is_running,
        "camera_count": len(pipeline.cameras),
        "cameras": pipeline.get_camera_status()
    }

@app.get("/pipeline/risk/{camera_id}")
def get_camera_risk(camera_id: str):
    """Get risk assessment for a specific camera"""
    try:
        risk_assessment = pipeline.get_risk_assessment(camera_id)
        return {
            "camera_id": camera_id,
            "risk_assessment": risk_assessment
        }
    except Exception as e:
        logger.error(f"Error getting risk assessment: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/pipeline/config")
def update_pipeline_config(config: PipelineConfigRequest):
    """Update pipeline configuration"""
    try:
        # Update config (in production, validate and apply changes)
        if config.detection_interval is not None:
            pipeline.config.detection_interval = config.detection_interval
        if config.alert_threshold is not None:
            pipeline.config.alert_threshold = config.alert_threshold
        if config.save_detections is not None:
            pipeline.config.save_detections = config.save_detections
            
        return {"message": "Pipeline configuration updated successfully"}
    except Exception as e:
        logger.error(f"Error updating pipeline config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# --- Health Check ---
@app.get("/health")
def health_check():
    return {"status": "ok", "pipeline_running": pipeline.is_running}

# --- Manual Detection Endpoint ---
@app.post("/detect")
async def detect(request: DetectionRequest):
    """Manual detection request (for testing)"""
    try:
        if request.camera_id not in pipeline.cameras:
            raise HTTPException(status_code=404, detail="Camera not found")
        
        camera_stream = pipeline.cameras[request.camera_id]
        frame = camera_stream.adapter.get_frame()
        
        if frame is None:
            return {"camera_id": request.camera_id, "detections": [], "error": "No frame available"}
        
        # Run detection
        detections = await pipeline.detection_engine.detect_objects(
            frame, request.camera_id, camera_stream.detection_count
        )
        
        # Convert detections to dict for JSON serialization
        detection_list = []
        for detection in detections:
            detection_list.append({
                "class_name": detection.class_name,
                "confidence": detection.confidence,
                "bbox": detection.bbox,
                "timestamp": detection.timestamp.isoformat(),
                "risk_level": detection.risk_level,
                "behavioral_score": detection.behavioral_score
            })
        
        return {
            "camera_id": request.camera_id,
            "detections": detection_list,
            "frame_shape": frame.shape if frame is not None else None
        }
        
    except Exception as e:
        logger.error(f"Error in manual detection: {e}")
        raise HTTPException(status_code=500, detail=str(e)) 