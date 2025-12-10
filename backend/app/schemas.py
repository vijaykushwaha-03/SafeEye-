"""
Pydantic Schemas for API Request/Response
"""

from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class AnalysisResponse(BaseModel):
    """Response from safety analysis"""
    report_id: int
    compliance_score: float
    risk_level: str
    violations: List[Dict[str, Any]]
    detections: Dict[str, Any]
    recommendations: List[str]
    confidence_score: float
    annotated_image: Optional[str] = None


class CameraStartRequest(BaseModel):
    """Request to start camera monitoring"""
    camera_name: str
    camera_source: str  # RTSP URL, webcam index, or file path
    frame_sample_rate: Optional[int] = 5


class CameraStatusResponse(BaseModel):
    """Camera status response"""
    camera_id: int
    name: str
    source: str
    is_active: bool
    created_at: str


class ReportListResponse(BaseModel):
    """List of safety reports"""
    total: int
    reports: List[Dict[str, Any]]
