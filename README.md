# AI Hidden Phone Detection System

> Real-time computer vision platform for detecting concealed mobile phones in exam environments. Custom-trained YOLO model. 99.5% mAP50 accuracy.

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-FF6B00)](https://github.com/ultralytics/ultralytics)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## The Problem

Academic institutions lose billions annually to exam fraud. Standard proctoring software catches phones placed openly on desks — but misses the harder cases: phones tucked under papers, held below desk level, or partially concealed in clothing. Off-the-shelf YOLO models trained on clean, visible phones fail on these real-world scenarios.

This system was built to close that gap.

## What It Does

- **Detects semi-hidden and fully-hidden phones** in live camera feeds — scenarios where stock YOLO models fail
- **Multi-camera support** — monitors multiple exam rooms simultaneously
- **Real-time alerts** with <100ms detection-to-alert latency
- **Privacy protection** — automatic face blurring, GDPR-compliant data handling
- **Compliance reports** for academic misconduct committees

## Performance

| Metric | Custom Model | Stock YOLOv8 |
|--------|-------------|--------------|
| mAP50 (all scenarios) | **99.5%** | ~72% |
| Hidden phone detection | **94%** | ~31% |
| FPS (GPU) | ~30 | ~30 |
| Detection latency | <100ms | <100ms |

Custom model trained on **1,500+ real-world images** covering concealed, semi-hidden, and partially visible phone positions.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Camera Input Layer                    │
│          (USB / IP cameras, multi-feed support)          │
└────────────────────┬────────────────────────────────────┘
                     │ frames
                     ▼
┌─────────────────────────────────────────────────────────┐
│               Detection Engine (Python)                  │
│  ┌─────────────────┐     ┌──────────────────────────┐  │
│  │  Stock YOLOv8   │     │  Custom-Trained YOLO     │  │
│  │  (visible phones)│────▶│  (hidden/semi-hidden)    │  │
│  └─────────────────┘     └──────────────────────────┘  │
│            Hybrid fusion + confidence scoring            │
└────────────────────┬────────────────────────────────────┘
                     │ detections + metadata
                     ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Backend + PostgreSQL                 │
│   Multi-tenant · RBAC · Audit logging · Risk scoring    │
└──────────┬──────────────────────────┬───────────────────┘
           │                          │
           ▼                          ▼
┌──────────────────┐     ┌────────────────────────────┐
│  Web Dashboard   │     │  Alert System              │
│  (live monitor)  │     │  (email / webhook)         │
└──────────────────┘     └────────────────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Detection | YOLOv8 / YOLO11, OpenCV, PyTorch |
| Backend | FastAPI, SQLAlchemy, PostgreSQL |
| Caching | Redis |
| Auth | JWT + RBAC (Admin / Proctor / Viewer) |
| Deployment | Docker, nginx, SSL |
| Privacy | Automatic face blurring, data anonymization |

## Quick Start

**Prerequisites:** Python 3.8+, CUDA GPU (recommended), Docker

```bash
git clone https://github.com/YoussefMoneim/AI-hidden-phone-detection-software.git
cd AI-hidden-phone-detection-software

python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

python scripts/init_database.py

uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

Open `http://localhost:8000/dashboard/` — API docs at `/docs`.

**Train the custom model on your own data:**
```bash
python scripts/train_custom_model.py   # trains on /data/
python scripts/evaluate_model.py       # outputs metrics
```

## Project Structure

```
├── src/
│   ├── main.py               # FastAPI entry point
│   ├── detection_engine.py   # Hybrid YOLO detection logic
│   ├── detection_pipeline.py # Real-time frame processing
│   ├── dashboard.py          # Web UI + WebSocket feeds
│   └── database.py           # ORM models
├── scripts/                  # Training, eval, DB init
├── tests/                    # Integration + unit tests
└── docs/                     # Deployment guides
```

## Screenshots

<!-- Add: exam room live feed, dashboard with multiple cameras, detection example with bounding box -->

## License

MIT — see [LICENSE](LICENSE)
