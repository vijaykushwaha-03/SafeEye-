"""
Configuration Management for SafeEye AI
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Keys
    gemini_api_key: str
    
    # Database
    database_url: str = "sqlite:///./safety_eye.db"
    
    # Model Paths
    yolo_model_path: str = "../models/yolov8n.pt"
    
    # Camera Settings
    rtsp_camera_url: str = ""
    frame_sample_rate: int = 5  # Process 1 frame every N seconds
    
    # Detection Thresholds
    detection_confidence: float = 0.5
    compliance_threshold: float = 80.0  # Minimum compliance score for safe operation
    
    # Application
    app_name: str = "SafeEye AI"
    debug: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
