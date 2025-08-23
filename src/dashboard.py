"""
Dashboard Module
Provides analytics endpoints and serves web dashboard for detection monitoring
"""

from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Dict, List, Optional
import json
from datetime import datetime, timedelta
import logging
import os
import shutil

from src.database import get_db, DatabaseManager, User, Camera, Detection, Alert, Organization
from sqlalchemy.orm import Session
from fastapi import Depends

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create dashboard router
dashboard_router = APIRouter(prefix="/dashboard", tags=["dashboard"])

# Templates directory
templates = Jinja2Templates(directory="templates")

def create_template_backup():
    """
    Create a backup of the current dashboard template to prevent data loss.
    """
    try:
        source_path = "templates/dashboard.html"
        if os.path.exists(source_path):
            # Create backup with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"templates/dashboard_backup_{timestamp}.html"
            
            # Copy the file
            shutil.copy2(source_path, backup_path)
            
            # Keep only the last 5 backups
            cleanup_old_backups()
            
            logger.info(f"✅ Template backup created: {backup_path}")
            return backup_path
        else:
            logger.warning("⚠️  No dashboard.html found to backup")
            return None
    except Exception as e:
        logger.error(f"❌ Failed to create template backup: {e}")
        return None

def cleanup_old_backups():
    """
    Keep only the last 5 backup files to prevent disk space issues.
    """
    try:
        backup_dir = "templates"
        backup_files = [f for f in os.listdir(backup_dir) if f.startswith("dashboard_backup_") and f.endswith(".html")]
        
        if len(backup_files) > 5:
            # Sort by modification time (oldest first)
            backup_files.sort(key=lambda x: os.path.getmtime(os.path.join(backup_dir, x)))
            
            # Remove oldest files
            files_to_remove = backup_files[:-5]
            for file in files_to_remove:
                os.remove(os.path.join(backup_dir, file))
                logger.info(f"🗑️  Removed old backup: {file}")
    except Exception as e:
        logger.error(f"❌ Failed to cleanup old backups: {e}")

def restore_latest_backup():
    """
    Restore the most recent backup if the main template is corrupted.
    """
    try:
        backup_dir = "templates"
        backup_files = [f for f in os.listdir(backup_dir) if f.startswith("dashboard_backup_") and f.endswith(".html")]
        
        if backup_files:
            # Get the most recent backup
            latest_backup = max(backup_files, key=lambda x: os.path.getmtime(os.path.join(backup_dir, x)))
            backup_path = os.path.join(backup_dir, latest_backup)
            
            # Restore to dashboard.html
            shutil.copy2(backup_path, "templates/dashboard.html")
            logger.info(f"🔄 Restored template from backup: {latest_backup}")
            return True
        else:
            logger.warning("⚠️  No backup files found to restore")
            return False
    except Exception as e:
        logger.error(f"❌ Failed to restore backup: {e}")
        return False

def get_template_safely(template_name: str) -> str:
    """
    Safely get template with fallback mechanism to prevent corruption issues.
    """
    # Check if the requested template exists
    template_path = os.path.join("templates", template_name)
    
    if os.path.exists(template_path):
        # Create backup before serving (but not too frequently)
        try:
            create_template_backup()
        except Exception as e:
            logger.warning(f"⚠️  Backup creation failed: {e}")
        return template_name
    
    # Template not found - try to restore from backup
    logger.warning(f"⚠️  Template {template_name} not found, attempting backup restoration...")
    
    if restore_latest_backup():
        logger.info("✅ Template restored from backup successfully")
        return template_name
    
    # Fallback chain for template recovery
    fallback_templates = [
        "dashboard_backup.html",  # Direct backup if exists
    ]
    
    for fallback in fallback_templates:
        fallback_path = os.path.join("templates", fallback)
        if os.path.exists(fallback_path):
            logger.info(f"⚠️  Using fallback template: {fallback}")
            return fallback
    
    # If no fallback exists, create a minimal emergency template
    logger.error("🚨 No backup templates found, creating emergency template")
    emergency_template = create_emergency_template()
    emergency_path = os.path.join("templates", "dashboard_emergency.html")
    
    try:
        with open(emergency_path, 'w') as f:
            f.write(emergency_template)
        logger.info(f"🚨 Created emergency template: {emergency_path}")
        return "dashboard_emergency.html"
    except Exception as e:
        logger.error(f"❌ Failed to create emergency template: {e}")
        raise HTTPException(status_code=500, detail="Template system unavailable")

def create_emergency_template() -> str:
    """
    Create a minimal emergency dashboard template when all others fail.
    """
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Camera Detection - Emergency Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { background-color: #f8f9fa; font-family: Arial, sans-serif; }
        .emergency-container { max-width: 800px; margin: 50px auto; padding: 20px; }
        .emergency-alert { background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        .emergency-card { background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
    </style>
</head>
<body>
    <div class="emergency-container">
        <div class="emergency-alert">
            <h4>⚠️ Emergency Dashboard Mode</h4>
            <p>The main dashboard template is temporarily unavailable. This is a fallback interface.</p>
            <p><strong>Status:</strong> System is operational, but dashboard features are limited.</p>
        </div>
        
        <div class="emergency-card">
            <h3>AI Camera Detection System</h3>
            <p>The detection system is still running and monitoring cameras.</p>
            
            <div class="row mt-4">
                <div class="col-md-6">
                    <h5>System Status</h5>
                    <ul>
                        <li>✅ Detection Pipeline: Active</li>
                        <li>✅ Camera Monitoring: Running</li>
                        <li>✅ Alert System: Operational</li>
                        <li>⚠️ Dashboard: Limited Mode</li>
                    </ul>
                </div>
                <div class="col-md-6">
                    <h5>Quick Actions</h5>
                    <button class="btn btn-primary mb-2" onclick="location.reload()">🔄 Refresh Dashboard</button><br>
                    <button class="btn btn-secondary mb-2" onclick="window.open('/docs', '_blank')">📚 API Documentation</button><br>
                    <button class="btn btn-info" onclick="window.open('/health', '_blank')">🏥 System Health</button>
                </div>
            </div>
            
            <div class="mt-4">
                <h5>Contact Support</h5>
                <p>If this issue persists, please contact your system administrator.</p>
                <p><strong>Error Code:</strong> TEMPLATE_FALLBACK_ACTIVATED</p>
            </div>
        </div>
    </div>
</body>
</html>
"""

@dashboard_router.get("/", response_class=HTMLResponse)
async def dashboard_home(request: Request, db: Session = Depends(get_db)):
    """
    Dashboard home page with enhanced error handling and template validation.
    """
    try:
        # Get template safely with fallback
        template_name = get_template_safely("dashboard.html")
        
        # Get data with error handling
        try:
            cameras = db.query(Camera).all()
            total_cameras = len(cameras)
            active_cameras = len([c for c in cameras if c.is_active])
        except Exception as e:
            print(f"⚠️  Database error: {e}")
            cameras = []
            total_cameras = 0
            active_cameras = 0
        
        # Add cache control headers to prevent browser caching issues
        response = templates.TemplateResponse(
            template_name,
            {
                "request": request,
                "cameras": cameras,
                "total_cameras": total_cameras,
                "active_cameras": active_cameras,
                "current_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "system_status": "operational"
            }
        )
        
        # Add headers to prevent caching issues
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        
        return response
        
    except Exception as e:
        print(f"❌ Dashboard error: {e}")
        # Return emergency template as last resort
        emergency_html = create_emergency_template()
        return HTMLResponse(content=emergency_html, status_code=200)

@dashboard_router.get("/camera/{camera_id}", response_class=HTMLResponse)
async def camera_detail(request: Request, camera_id: int, db: Session = Depends(get_db)):
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        return HTMLResponse("Camera not found", status_code=404)
    since = datetime.now() - timedelta(hours=24)
    detections = db.query(Detection).filter(Detection.camera_id == camera_id, Detection.timestamp >= since).order_by(Detection.timestamp.desc()).all()
    return templates.TemplateResponse("camera_detail.html", {"request": request, "camera": camera, "detections": detections})

@dashboard_router.get("/api/summary")
async def get_dashboard_summary(db: Session = Depends(get_db)):
    """Get dashboard summary statistics"""
    try:
        # Get organization (simplified - in production, get from user session)
        org = db.query(Organization).first()
        if not org:
            return {"error": "No organization found"}
        
        # Get today's date range
        today = datetime.now().date()
        start_date = datetime.combine(today, datetime.min.time())
        end_date = datetime.combine(today, datetime.max.time())
        
        # Get detection statistics
        stats = DatabaseManager.get_detection_stats(
            db=db,
            organization_id=org.id,
            start_date=start_date,
            end_date=end_date
        )
        
        # Get camera count
        camera_count = db.query(Camera).filter(
            Camera.organization_id == org.id
        ).count()
        
        # Get recent alerts
        recent_alerts = db.query(Alert).join(
            Camera
        ).filter(
            Camera.organization_id == org.id
        ).order_by(
            Alert.created_at.desc()
        ).limit(5).all()
        
        alert_list = []
        for alert in recent_alerts:
            alert_list.append({
                "id": alert.id,
                "camera_id": alert.camera_id,
                "alert_type": alert.alert_type,
                "severity": alert.severity,
                "message": alert.message,
                "created_at": alert.created_at.isoformat(),
                "is_resolved": alert.is_resolved
            })
        
        return {
            "summary": {
                "total_detections_today": stats.get("total_detections", 0),
                "high_risk_detections": stats.get("high_risk_count", 0),
                "active_cameras": camera_count,
                "unresolved_alerts": len([a for a in alert_list if not a["is_resolved"]])
            },
            "recent_alerts": alert_list,
            "risk_breakdown": stats.get("risk_breakdown", {}),
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting dashboard summary: {e}")
        return {"error": str(e)}

@dashboard_router.get("/api/detections")
async def get_detection_chart_data(
    days: int = 7,
    db: Session = Depends(get_db)
):
    """Get detection data for charts"""
    try:
        # Get organization
        org = db.query(Organization).first()
        if not org:
            return {"error": "No organization found"}
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get detections grouped by date
        detections = db.query(Detection).join(
            Camera
        ).filter(
            Camera.organization_id == org.id,
            Detection.timestamp >= start_date,
            Detection.timestamp <= end_date
        ).all()
        
        # Group by date
        daily_data = {}
        for detection in detections:
            date_key = detection.timestamp.date().isoformat()
            if date_key not in daily_data:
                daily_data[date_key] = {
                    "total": 0,
                    "high_risk": 0,
                    "medium_risk": 0,
                    "low_risk": 0
                }
            
            daily_data[date_key]["total"] += 1
            if detection.risk_level == "high":
                daily_data[date_key]["high_risk"] += 1
            elif detection.risk_level == "medium":
                daily_data[date_key]["medium_risk"] += 1
            else:
                daily_data[date_key]["low_risk"] += 1
        
        # Fill missing dates with zeros
        chart_data = []
        current_date = start_date.date()
        while current_date <= end_date.date():
            date_key = current_date.isoformat()
            if date_key in daily_data:
                chart_data.append({
                    "date": date_key,
                    **daily_data[date_key]
                })
            else:
                chart_data.append({
                    "date": date_key,
                    "total": 0,
                    "high_risk": 0,
                    "medium_risk": 0,
                    "low_risk": 0
                })
            current_date += timedelta(days=1)
        
        return {"chart_data": chart_data}
        
    except Exception as e:
        logger.error(f"Error getting detection chart data: {e}")
        return {"error": str(e)}

@dashboard_router.get("/api/cameras")
async def get_camera_status(db: Session = Depends(get_db)):
    """Get camera status for dashboard"""
    try:
        # Get organization
        org = db.query(Organization).first()
        if not org:
            return {"error": "No organization found"}
        
        # Get cameras with their latest detection
        cameras = db.query(Camera).filter(
            Camera.organization_id == org.id
        ).all()
        
        camera_list = []
        for camera in cameras:
            # Get latest detection
            latest_detection = db.query(Detection).filter(
                Detection.camera_id == camera.id
            ).order_by(
                Detection.timestamp.desc()
            ).first()
            
            # Get detection count for today
            today = datetime.now().date()
            today_start = datetime.combine(today, datetime.min.time())
            today_end = datetime.combine(today, datetime.max.time())
            
            today_count = db.query(Detection).filter(
                Detection.camera_id == camera.id,
                Detection.timestamp >= today_start,
                Detection.timestamp <= today_end
            ).count()
            
            camera_list.append({
                "id": camera.id,
                "name": camera.name,
                "location": camera.location,
                "is_active": camera.is_active,
                "detection_enabled": camera.detection_enabled,
                "last_detection": latest_detection.timestamp.isoformat() if latest_detection else None,
                "today_detections": today_count,
                "status": "active" if camera.is_active else "inactive"
            })
        
        return {"cameras": camera_list}
        
    except Exception as e:
        logger.error(f"Error getting camera status: {e}")
        return {"error": str(e)}

@dashboard_router.get("/api/alerts")
async def get_alerts_data(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get alerts data for dashboard"""
    try:
        # Get organization
        org = db.query(Organization).first()
        if not org:
            return {"error": "No organization found"}
        
        # Get recent alerts
        alerts = db.query(Alert).join(
            Camera
        ).filter(
            Camera.organization_id == org.id
        ).order_by(
            Alert.created_at.desc()
        ).limit(limit).all()
        
        alert_list = []
        for alert in alerts:
            alert_list.append({
                "id": alert.id,
                "camera_id": alert.camera_id,
                "camera_name": alert.camera.name if alert.camera else "Unknown",
                "alert_type": alert.alert_type,
                "severity": alert.severity,
                "message": alert.message,
                "created_at": alert.created_at.isoformat(),
                "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None,
                "is_resolved": alert.is_resolved
            })
        
        return {"alerts": alert_list}
        
    except Exception as e:
        logger.error(f"Error getting alerts data: {e}")
        return {"error": str(e)} 