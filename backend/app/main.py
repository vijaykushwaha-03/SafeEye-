"""
SafeEye AI Backend Application Entry Point
"""

from fastapi import FastAPI, File, UploadFile, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session, select
from typing import List, Optional
import os
import shutil
from pathlib import Path
import asyncio
import json
from datetime import datetime

from .config import get_settings
from .database import get_session, init_db
from .models import SafetyReport, Violation, CameraFeed
from .schemas import (
    AnalysisResponse,
    CameraStartRequest,
    CameraStatusResponse,
    ReportListResponse
)
from .services.yolo_detector import YOLODetector
from .services.gemini_reasoner import GeminiReasoner
from .services.verifier import SafetyVerifier
from .services.camera_service import CameraService

settings = get_settings()
app = FastAPI(
    title="SafeEye AI",
    description="Real-Time Workplace Safety Compliance Detector",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
yolo_detector = YOLODetector(settings.yolo_model_path)
gemini_reasoner = GeminiReasoner(settings.gemini_api_key)
verifier = SafetyVerifier()
camera_service = CameraService(yolo_detector, gemini_reasoner, verifier)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print("✅ SafeEye AI Backend Started")
    print(f"📊 YOLO Model: {settings.yolo_model_path}")
    print(f"🤖 Gemini Model: Gemini 2.0 Flash")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "SafeEye AI",
        "version": "1.0.0"
    }


@app.post("/api/analyze/image", response_model=AnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...),
    session: Session = Depends(get_session)
):
    """
    Analyze uploaded image for safety compliance
    """
    try:
        # Save uploaded file
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)
        
        file_path = upload_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Step 1: YOLO Detection
        detection_result = yolo_detector.detect(str(file_path))
        
        # Step 2: Gemini Reasoning
        gemini_analysis = await gemini_reasoner.analyze_safety(detection_result)
        
        # Step 3: Verification
        verified_result = verifier.verify(detection_result, gemini_analysis)
        
        # Store in database
        report = SafetyReport(
            image_path=str(file_path),
            compliance_score=verified_result["compliance_score"],
            risk_level=verified_result["risk_level"],
            workers_detected=detection_result["workers"],
            helmets_detected=detection_result["helmets"],
            vests_detected=detection_result["vests"],
            gloves_detected=detection_result["gloves"],
            hazards_detected=detection_result["hazards"],
            confidence_score=verified_result["confidence_score"],
            analysis_summary=verified_result["summary"]
        )
        
        session.add(report)
        session.commit()
        session.refresh(report)
        
        # Store violations
        for violation_data in verified_result["violations"]:
            violation = Violation(
                report_id=report.id,
                severity=violation_data["severity"],
                description=violation_data["description"],
                recommendation=violation_data["recommendation"]
            )
            session.add(violation)
        
        session.commit()
        
        # Prepare response
        return AnalysisResponse(
            report_id=report.id,
            compliance_score=report.compliance_score,
            risk_level=report.risk_level,
            violations=verified_result["violations"],
            detections=detection_result,
            recommendations=verified_result["recommendations"],
            confidence_score=verified_result["confidence_score"],
            annotated_image=detection_result.get("annotated_image_base64")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/api/camera/start")
async def start_camera(
    request: CameraStartRequest,
    session: Session = Depends(get_session)
):
    """
    Start live CCTV camera monitoring
    """
    try:
        # Store camera configuration
        camera = CameraFeed(
            name=request.camera_name,
            source=request.camera_source,
            is_active=True,
            frame_sample_rate=request.frame_sample_rate or 5
        )
        session.add(camera)
        session.commit()
        
        # Start camera monitoring
        await camera_service.start_monitoring(
            camera_source=request.camera_source,
            camera_id=camera.id,
            frame_sample_rate=camera.frame_sample_rate,
            callback=lambda result: asyncio.create_task(manager.broadcast(result))
        )
        
        return {
            "status": "started",
            "camera_id": camera.id,
            "message": f"Monitoring started for {request.camera_name}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start camera: {str(e)}")


@app.post("/api/camera/stop/{camera_id}")
async def stop_camera(camera_id: int, session: Session = Depends(get_session)):
    """
    Stop live camera monitoring
    """
    try:
        camera = session.get(CameraFeed, camera_id)
        if not camera:
            raise HTTPException(status_code=404, detail="Camera not found")
        
        await camera_service.stop_monitoring(camera_id)
        
        camera.is_active = False
        session.add(camera)
        session.commit()
        
        return {
            "status": "stopped",
            "camera_id": camera_id,
            "message": "Camera monitoring stopped"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop camera: {str(e)}")


@app.get("/api/camera/status")
async def camera_status(session: Session = Depends(get_session)):
    """
    Get status of all cameras
    """
    cameras = session.exec(select(CameraFeed)).all()
    return {
        "cameras": [
            {
                "id": cam.id,
                "name": cam.name,
                "source": cam.source,
                "is_active": cam.is_active,
                "created_at": cam.created_at.isoformat()
            }
            for cam in cameras
        ]
    }


@app.get("/api/reports", response_model=ReportListResponse)
async def get_reports(
    limit: int = 10,
    offset: int = 0,
    session: Session = Depends(get_session)
):
    """
    Get historical safety reports
    """
    reports = session.exec(
        select(SafetyReport).offset(offset).limit(limit).order_by(SafetyReport.created_at.desc())
    ).all()
    
    total = session.exec(select(SafetyReport)).all()
    
    return ReportListResponse(
        total=len(total),
        reports=[
            {
                "id": report.id,
                "compliance_score": report.compliance_score,
                "risk_level": report.risk_level,
                "created_at": report.created_at.isoformat(),
                "workers_detected": report.workers_detected,
                "violations_count": len(report.violations)
            }
            for report in reports
        ]
    )


@app.get("/api/reports/{report_id}")
async def get_report(report_id: int, session: Session = Depends(get_session)):
    """
    Get specific safety report with violations
    """
    report = session.get(SafetyReport, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return {
        "id": report.id,
        "compliance_score": report.compliance_score,
        "risk_level": report.risk_level,
        "workers_detected": report.workers_detected,
        "helmets_detected": report.helmets_detected,
        "vests_detected": report.vests_detected,
        "gloves_detected": report.gloves_detected,
        "hazards_detected": report.hazards_detected,
        "confidence_score": report.confidence_score,
        "analysis_summary": report.analysis_summary,
        "created_at": report.created_at.isoformat(),
        "violations": [
            {
                "severity": v.severity,
                "description": v.description,
                "recommendation": v.recommendation
            }
            for v in report.violations
        ]
    }


@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time safety alerts
    """
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
