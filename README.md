# 🛡️ SafeEye AI - Real-Time Workplace Safety Compliance Detector

> **Powered by Gemini AI + YOLO v8** | Live CCTV Monitoring | Critical Violation Alerts

SafeEye AI automatically detects workplace safety violations using computer vision and AI reasoning. Monitor construction sites, factories, and warehouses in real-time to ensure worker safety compliance.

---

## 🎯 Features

- ✅ **YOLO v8 Detection**: Identify workers, helmets, safety vests, gloves, and hazards
- 🤖 **Gemini AI Reasoning**: Intelligent violation analysis with risk assessment
- 🔍 **Anti-Hallucination Verification**: Cross-check AI claims against actual detections
- 📹 **Live CCTV Monitoring**: Real-time camera feed analysis with WebSocket alerts
- 🚨 **Critical Red Alerts**: Prominent visual and audio warnings for violations
- 🎨 **Professional Dashboard**: Beautiful dark theme with glassmorphism effects
- 📊 **Compliance Scoring**: 0-100% safety compliance metrics
- 📸 **Image & Video Support**: Upload images or connect live cameras

---

## 🏗️ Architecture

```
📸 Input (Image/CCTV) 
    ↓
🔍 YOLO v8 Detection (Workers, Safety Gear, Hazards)
    ↓
🤖 Gemini AI Reasoning (Violation Analysis, Risk Assessment)
    ↓
✅ Verification Layer (Anti-Hallucination)
    ↓
📊 Safety Report (Compliance Score, Violations, Recommendations)
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Google Gemini API Key ([Get it here](https://makersuite.google.com/app/apikey))
- Webcam or RTSP camera (optional, for live monitoring)

### Installation

1. **Clone or navigate to project directory**
```bash
cd c:\Users\vijay\OneDrive\Desktop\Hackthon
```

2. **Run the setup script**
```bash
# Windows PowerShell
.\setup.ps1
```

Or manually:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# OR
.\venv\Scripts\activate.bat  # Windows CMD

# Install dependencies
pip install -r backend\requirements.txt
```

3. **Configure environment variables**
```bash
# Copy example env file
cp backend\.env.example backend\.env

# Edit .env file and add your Gemini API key
notepad backend\.env
```

Required in `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

4. **Run the application**
```bash
# Start backend server
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In another terminal, serve frontend
cd frontend
python -m http.server 8080
```

5. **Open browser**
```
http://localhost:8080
```

---

## 📖 Usage

### Upload Image Analysis

1. Click **"Upload Image"** or drag & drop a workplace photo
2. Wait for analysis (5-10 seconds)
3. Review compliance score, violations, and recommendations
4. See red bounding boxes on workers without safety equipment

### Live Camera Monitoring

1. Click **"Start Live Camera"**
2. Enter camera source:
   - `0` for webcam
   - RTSP URL for IP camera (e.g., `rtsp://username:password@192.168.1.100:554/stream`)
3. Click **"Connect"**
4. Receive real-time violation alerts every 5 seconds
5. Critical violations trigger red alert banners with sound

---

## 🎨 UI Features

### Critical Red Alert System
- **Red banner** slides down for CRITICAL/HIGH violations
- **Shake animation** to grab attention
- **Audio beep** for critical alerts
- **Detailed violation** messages

### Bounding Box Visualization
- **Green boxes**: Workers with proper safety equipment
- **Red boxes**: Workers missing helmets, vests, or gloves
- **Real-time overlay** on camera feed

### Compliance Dashboard
- **Live compliance score** (0-100%)
- **Risk level indicator** (CRITICAL, HIGH, MEDIUM, LOW)
- **Detection counts** (workers, helmets, vests, gloves, hazards)
- **Violation list** with severity badges
- **Actionable recommendations**

---

## 📁 Project Structure

```
SafeEye-AI/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # SQLModel database
│   │   ├── models.py            # Database models
│   │   ├── schemas.py           # Pydantic schemas
│   │   └── services/
│   │       ├── yolo_detector.py      # YOLO v8 detection
│   │       ├── gemini_reasoner.py    # Gemini AI reasoning
│   │       ├── verifier.py           # Verification layer
│   │       └── camera_service.py     # CCTV monitoring
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css           # Professional dashboard styles
│   └── js/
│       ├── app.js              # Main application
│       └── camera.js           # Camera monitoring
├── test_images/                # Sample workplace images
├── uploads/                    # User uploaded files
└── README.md
```

---

## 🔧 Configuration

### Environment Variables (`.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | **Required** |
| `DATABASE_URL` | SQLite database path | `sqlite:///./safety_eye.db` |
| `YOLO_MODEL_PATH` | YOLO model weights | `../models/yolov8n.pt` |
| `FRAME_SAMPLE_RATE` | Process 1 frame every N seconds | `5` |
| `DETECTION_CONFIDENCE` | YOLO confidence threshold | `0.5` |
| `COMPLIANCE_THRESHOLD` | Minimum safe compliance score | `80.0` |

### Camera Sources

- **Webcam**: `0` (or `1`, `2` for multiple webcams)
- **RTSP Camera**: `rtsp://username:password@ip:port/stream`
- **Video File**: `/path/to/video.mp4`

---

## 📊 API Endpoints

### Image Analysis
```http
POST /api/analyze/image
Content-Type: multipart/form-data

file: <image_file>
```

### Camera Control
```http
POST /api/camera/start
Content-Type: application/json

{
  "camera_name": "Site Camera 1",
  "camera_source": "0",
  "frame_sample_rate": 5
}
```

```http
POST /api/camera/stop/{camera_id}
```

### Reports
```http
GET /api/reports
GET /api/reports/{report_id}
```

### WebSocket (Real-time Updates)
```javascript
ws://localhost:8000/ws/live
```

---

## 🧪 Testing

Sample test images are included in `test_images/` directory. Use these to verify:
- Worker detection
- Helmet/vest compliance
- Hazard zone identification
- Violation reporting

---

## 🎯 Safety Standards

SafeEye AI evaluates compliance based on:
- **OSHA regulations** (hard hat requirements)
- **High-visibility clothing** in hazard zones
- **PPE (Personal Protective Equipment)** standards
- **Hazard proximity** detection

---

## 🚧 Custom Model Training

For production use, train a custom YOLO model with safety gear classes:

1. Collect labeled dataset with:
   - Workers
   - Hard hats/helmets
   - Safety vests
   - Gloves
   - Hazard zones

2. Train using Ultralytics:
```bash
yolo train data=safety_gear.yaml model=yolov8n.pt epochs=100
```

3. Update `YOLO_MODEL_PATH` in `.env`

---

## 🐛 Troubleshooting

### "Failed to start camera"
- Verify camera source is correct
- Check camera permissions
- Test with webcam (`0`) first

### "Analysis failed"
- Ensure backend server is running (`http://localhost:8000`)
- Check Gemini API key in `.env`
- Verify internet connection

### "No workers detected"
- Use images with clear visibility of people
- Adjust `DETECTION_CONFIDENCE` threshold
- Ensure adequate lighting in images

---

## 📜 License

MIT License - Feel free to use for workplace safety monitoring.

---

## 🙏 Acknowledgments

- **Ultralytics YOLO** for object detection
- **Google Gemini** for AI reasoning
- **FastAPI** for backend framework
- **OSHA** for safety standards

---

## 📞 Support

For issues or questions, check:
- Backend logs in terminal
- Browser console (F12)
- Network tab for API errors

---

**Built for hackathon** | **Powered by Gemini 3** | **SafeEye AI © 2024**
