#!/usr/bin/env python3
"""
Database initialization script for the AI Camera Detection SaaS Platform
Creates tables and sample data for testing
"""

import asyncio
from src.database import init_db, DatabaseManager, SessionLocal
from passlib.context import CryptContext

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_sample_data():
    """Create sample data for testing"""
    db = SessionLocal()
    
    try:
        # Create sample organization
        print("🏢 Creating sample organization...")
        org = DatabaseManager.create_organization(
            db=db,
            name="Sample University",
            domain="sample.edu",
            subscription_plan="pro"
        )
        print(f"✅ Organization created: {org.name}")
        
        # Create sample admin user
        print("👤 Creating sample admin user...")
        admin_user = DatabaseManager.create_user(
            db=db,
            username="admin",
            email="admin@sample.edu",
            hashed_password=hash_password("admin123"),
            full_name="System Administrator",
            organization_id=org.id,
            role="admin"
        )
        print(f"✅ Admin user created: {admin_user.username}")
        
        # Create sample proctor user
        print("👨‍🏫 Creating sample proctor user...")
        proctor_user = DatabaseManager.create_user(
            db=db,
            username="proctor",
            email="proctor@sample.edu",
            hashed_password=hash_password("proctor123"),
            full_name="Exam Proctor",
            organization_id=org.id,
            role="proctor"
        )
        print(f"✅ Proctor user created: {proctor_user.username}")
        
        # Create sample cameras
        print("📷 Creating sample cameras...")
        camera1 = DatabaseManager.create_camera(
            db=db,
            name="Exam Hall 1",
            source="0",  # USB camera
            organization_id=org.id,
            owner_id=admin_user.id,
            location="Main Campus - Building A",
            description="Primary examination hall with 50 seats"
        )
        print(f"✅ Camera created: {camera1.name}")
        
        camera2 = DatabaseManager.create_camera(
            db=db,
            name="Exam Hall 2",
            source="rtsp://192.168.1.100:554/stream1",
            organization_id=org.id,
            owner_id=admin_user.id,
            location="Main Campus - Building B",
            description="Secondary examination hall with 30 seats"
        )
        print(f"✅ Camera created: {camera2.name}")
        
        # Create sample detections (for testing analytics)
        print("🔍 Creating sample detection data...")
        import random
        from datetime import datetime, timedelta
        
        # Generate sample detections over the last 7 days
        for i in range(50):
            detection_time = datetime.now() - timedelta(
                days=random.randint(0, 7),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )
            
            camera_id = random.choice([camera1.id, camera2.id])
            class_name = random.choice(["phone", "laptop", "tablet", "headphones"])
            confidence = random.uniform(0.6, 0.95)
            risk_level = "high" if confidence > 0.8 else "medium" if confidence > 0.7 else "low"
            
            detection = DatabaseManager.log_detection(
                db=db,
                camera_id=camera_id,
                class_name=class_name,
                confidence=confidence,
                bbox=[random.randint(100, 500), random.randint(100, 300), 
                      random.randint(600, 800), random.randint(400, 600)],
                risk_level=risk_level,
                behavioral_score=random.uniform(0.3, 0.9),
                frame_id=i
            )
            
            # Create alerts for high-risk detections
            if risk_level == "high":
                alert = DatabaseManager.create_alert(
                    db=db,
                    detection_id=detection.id,
                    camera_id=camera_id,
                    alert_type=f"{class_name}_detected",
                    severity="high",
                    message=f"High-confidence {class_name} detection in exam hall"
                )
        
        print(f"✅ Created 50 sample detections with alerts")
        
        # Create sample audit logs
        print("📝 Creating sample audit logs...")
        for i in range(20):
            DatabaseManager.log_audit(
                db=db,
                user_id=random.choice([admin_user.id, proctor_user.id]),
                action=random.choice(["login", "view_detection", "modify_camera", "view_analytics"]),
                resource_type=random.choice(["camera", "detection", "user", "system"]),
                resource_id=random.randint(1, 10),
                ip_address=f"192.168.1.{random.randint(100, 200)}",
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                details={"session_id": f"session_{i}", "browser": "Chrome"}
            )
        
        print(f"✅ Created 20 sample audit logs")
        
        print("\n🎉 Database initialization completed successfully!")
        print(f"📊 Sample data created:")
        print(f"   - 1 Organization: {org.name}")
        print(f"   - 2 Users: {admin_user.username}, {proctor_user.username}")
        print(f"   - 2 Cameras: {camera1.name}, {camera2.name}")
        print(f"   - 50 Detections with alerts")
        print(f"   - 20 Audit logs")
        print(f"\n🔑 Login credentials:")
        print(f"   Admin: {admin_user.username} / admin123")
        print(f"   Proctor: {proctor_user.username} / proctor123")
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """Main initialization function"""
    print("🚀 Initializing AI Camera Detection SaaS Database...")
    
    # Initialize database tables
    print("📋 Creating database tables...")
    init_db()
    print("✅ Database tables created")
    
    # Create sample data
    create_sample_data()

if __name__ == "__main__":
    main() 