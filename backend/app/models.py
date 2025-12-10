"""
Database Models for SafeEye AI
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class SafetyReport(SQLModel, table=True):
    """Safety analysis report"""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    image_path: str
    compliance_score: float  # 0-100
    risk_level: str  # CRITICAL, HIGH, MEDIUM, LOW
    
    # Detection counts
    workers_detected: int
    helmets_detected: int
    vests_detected: int
    gloves_detected: int
    hazards_detected: int
    
    # Analysis
    confidence_score: float  # 0-1
    analysis_summary: str
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    violations: List["Violation"] = Relationship(back_populates="report")


class Violation(SQLModel, table=True):
    """Safety violation record"""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    report_id: int = Field(foreign_key="safetyreport.id")
    
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    description: str
    recommendation: str
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    report: Optional[SafetyReport] = Relationship(back_populates="violations")


class CameraFeed(SQLModel, table=True):
    """CCTV Camera configuration"""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    source: str  # RTSP URL, webcam index, or video file path
    is_active: bool = Field(default=False)
    frame_sample_rate: int = Field(default=5)  # Sample every N seconds
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: Optional[datetime] = None
