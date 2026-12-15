> **Historical design note.** The [final error analysis](evaluation/REPORT.md) supersedes the performance and deployment claims below. This prototype is not validated for operational use.

# 🏗️ Project Architecture & Structure

## **System Overview**

This AI-powered academic integrity platform is built with a modern, scalable architecture designed for production deployment in educational institutions.

## **Core Architecture**

```
┌─────────────────────────────────────────────────────────────┐
│                    Client Layer                              │
├─────────────────────────────────────────────────────────────┤
│  Web Dashboard  │  Mobile App  │  API Clients  │  LMS      │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                   API Gateway Layer                         │
├─────────────────────────────────────────────────────────────┤
│                    FastAPI Application                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │   Auth     │ │  Camera     │ │ Detection   │          │
│  │  Service   │ │ Management  │ │ Pipeline    │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                  AI/ML Processing Layer                     │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │  YOLO      │ │  OpenCV     │ │  Custom     │          │
│  │  Models    │ │  Pipeline   │ │  Models     │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                               │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │PostgreSQL  │ │   Redis     │ │  File       │          │
│  │(Metadata)  │ │ (Cache/Queue)│ │ Storage    │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

## **Directory Structure**

```
ai-academic-integrity/
├── 📁 src/                          # Core application source code
│   ├── 🐍 main.py                   # FastAPI application entry point
│   ├── 🐍 detection_engine.py       # AI detection engine with custom models
│   ├── 🐍 detection_pipeline.py     # Real-time processing pipeline
│   ├── 🐍 dashboard.py              # Web dashboard and analytics
│   ├── 🐍 database.py               # Database models and utilities
│   ├── 🐍 camera_adapter.py         # Camera integration layer
│   ├── 🐍 privacy_protection.py     # Privacy and security features
│   ├── 🐍 lms_integration.py        # Learning Management System integration
│   └── 🐍 image_storage.py          # Image storage and management
│
├── 📁 models/                        # AI models (excluded from Git)
│   ├── 📁 pretrained/               # Pre-trained YOLO models
│   ├── 📁 custom/                    # Custom-trained models
│   └── 📁 weights/                   # Model weight files
│
├── 📁 templates/                     # Web dashboard templates
│   ├── 📄 dashboard.html             # Main dashboard interface
│   ├── 📄 camera_detail.html         # Camera management interface
│   └── 📁 components/                # Reusable UI components
│
├── 📁 scripts/                       # Utility and deployment scripts
│   ├── 🐍 init_database.py          # Database initialization
│   ├── 🐍 train_custom_model.py     # Model training pipeline
│   ├── 🐍 deploy_production.py      # Production deployment
│   └── 🐍 backup_professional.sh    # Backup and maintenance
│
├── 📁 tests/                         # Comprehensive test suite
│   ├── 🐍 test_detection_engine.py   # AI engine tests
│   ├── 🐍 test_dashboard.py          # Dashboard functionality tests
│   ├── 🐍 test_integration.py        # End-to-end integration tests
│   └── 📁 fixtures/                  # Test data and fixtures
│
├── 📁 docs/                          # Documentation and guides
│   ├── 📄 API_REFERENCE.md           # Complete API documentation
│   ├── 📄 DEPLOYMENT_GUIDE.md        # Production deployment guide
│   ├── 📄 MODEL_TRAINING.md          # Custom model development
│   └── 📄 USER_MANUAL.md             # End-user documentation
│
├── 📁 config/                        # Configuration files
│   ├── 📄 settings.py                # Application settings
│   ├── 📄 database.py                # Database configuration
│   └── 📄 logging.py                 # Logging configuration
│
├── 📁 monitoring/                    # System monitoring and metrics
│   ├── 📄 health_checks.py           # Health monitoring
│   ├── 📄 performance_metrics.py     # Performance tracking
│   └── 📄 alerting.py                # System alerting
│
├── 📁 ssl/                           # SSL certificates and security
├── 📁 logs/                          # Application logs
├── 📁 backups/                       # System backups
├── 📁 data/                          # Data storage (excluded from Git)
├── 📁 detection_images/              # Detection results (excluded from Git)
│
├── 📄 README.md                      # Project overview and setup
├── 📄 requirements.txt               # Python dependencies
├── 📄 LICENSE                        # MIT License
├── 📄 .gitignore                     # Git ignore rules
├── 📄 Makefile                       # Build and deployment commands
├── 📄 docker-compose.yml             # Docker orchestration
├── 📄 Dockerfile                     # Container definition
└── 📄 alembic.ini                    # Database migration configuration
```

## **Key Components**

### **1. Detection Engine (`src/detection_engine.py`)**
- **Custom YOLO models** trained on real-world phone detection scenarios
- **Hybrid detection system** combining default and custom models
- **Real-time processing** with GPU acceleration support
- **Privacy protection** with automatic face blurring

### **2. Real-time Pipeline (`src/detection_pipeline.py`)**
- **Multi-camera support** with scalable architecture
- **Asynchronous processing** for high-performance detection
- **Event-driven architecture** with real-time alerts
- **Load balancing** and failover mechanisms

### **3. Web Dashboard (`src/dashboard.py`)**
- **Real-time monitoring** with live detection feeds
- **Analytics and reporting** with interactive charts
- **Role-based access control** for different user types
- **Responsive design** for all device types

### **4. Database Layer (`src/database.py`)**
- **Multi-tenant architecture** supporting multiple organizations
- **Audit logging** for compliance and security
- **Scalable design** with connection pooling
- **Migration support** with Alembic

## **Technology Stack**

### **Backend & API**
- **FastAPI**: High-performance web framework with automatic API documentation
- **SQLAlchemy**: Modern Python ORM with async support
- **PostgreSQL**: Robust relational database for production use
- **Redis**: In-memory cache and message broker

### **AI/ML & Computer Vision**
- **YOLOv8/YOLO11**: State-of-the-art object detection
- **PyTorch**: Deep learning framework for custom models
- **OpenCV**: Computer vision and image processing
- **Custom Models**: Trained on 1500+ real-world scenarios

### **Frontend & UI**
- **HTML5/CSS3**: Modern, responsive web interface
- **JavaScript**: Real-time updates and interactivity
- **Chart.js**: Data visualization and analytics
- **WebSocket**: Live communication and updates

### **DevOps & Deployment**
- **Docker**: Containerized deployment and scaling
- **Nginx**: Reverse proxy and load balancing
- **SSL/TLS**: Secure communication and certificates
- **Supervisor**: Process management and monitoring

## **Security Features**

- **JWT Authentication**: Secure token-based authentication
- **Role-based Access Control**: Granular permissions for different user types
- **Data Encryption**: At-rest and in-transit encryption
- **Privacy Protection**: Automatic face blurring and data anonymization
- **Audit Logging**: Complete activity trail for compliance

## **Performance Characteristics**

- **Detection Speed**: ~30 FPS per camera (with GPU)
- **Accuracy**: 99.5% mAP50 (custom model)
- **Scalability**: Supports 10+ cameras simultaneously
- **Latency**: <100ms detection-to-alert time
- **Uptime**: 99.9% availability with monitoring

## **Deployment Options**

### **Development**
- Local development with hot-reload
- SQLite database for simplicity
- Local model inference

### **Production**
- Docker containers for consistency
- PostgreSQL for data persistence
- Redis for caching and queues
- SSL/TLS for security
- Load balancing for scalability

This architecture demonstrates advanced skills in:
- **System Design** and **Scalability**
- **AI/ML Integration** and **Real-time Processing**
- **Full-stack Development** and **DevOps**
- **Security** and **Compliance**
- **Production Deployment** and **Monitoring**
