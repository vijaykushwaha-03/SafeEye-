"""
CCTV Camera Service for Live Monitoring
"""

import cv2
import asyncio
import time
from typing import Dict, Any, Callable, Optional
import numpy as np
from datetime import datetime


class CameraService:
    """Service for live CCTV camera monitoring"""
    
    def __init__(self, yolo_detector, gemini_reasoner, verifier):
        """
        Initialize camera service
        
        Args:
            yolo_detector: YOLO detection service
            gemini_reasoner: Gemini reasoning service
            verifier: Safety verification service
        """
        self.yolo_detector = yolo_detector
        self.gemini_reasoner = gemini_reasoner
        self.verifier = verifier
        
        self.active_cameras = {}
        self.monitoring_tasks = {}
    
    async def start_monitoring(
        self,
        camera_source: str,
        camera_id: int,
        frame_sample_rate: int = 5,
        callback: Optional[Callable] = None
    ):
        """
        Start monitoring a camera feed
        
        Args:
            camera_source: RTSP URL, webcam index, or video file path
            camera_id: Database ID of camera
            frame_sample_rate: Process 1 frame every N seconds
            callback: Async function to call with results
        """
        # Create monitoring task
        task = asyncio.create_task(
            self._monitor_camera(camera_source, camera_id, frame_sample_rate, callback)
        )
        
        self.monitoring_tasks[camera_id] = task
        self.active_cameras[camera_id] = {
            "source": camera_source,
            "started_at": datetime.now(),
            "status": "active"
        }
    
    async def stop_monitoring(self, camera_id: int):
        """
        Stop monitoring a camera
        
        Args:
            camera_id: Database ID of camera
        """
        if camera_id in self.monitoring_tasks:
            task = self.monitoring_tasks[camera_id]
            task.cancel()
            
            try:
                await task
            except asyncio.CancelledError:
                pass
            
            del self.monitoring_tasks[camera_id]
            del self.active_cameras[camera_id]
    
    async def _monitor_camera(
        self,
        camera_source: str,
        camera_id: int,
        frame_sample_rate: int,
        callback: Optional[Callable]
    ):
        """
        Monitor camera feed continuously
        
        Args:
            camera_source: RTSP URL, webcam index, or video file
            camera_id: Database ID of camera
            frame_sample_rate: Seconds between frame processing
            callback: Function to call with results
        """
        print(f"📹 Starting camera monitoring: {camera_source}")
        
        # Open video capture
        # Try to parse as integer (webcam index)
        try:
            source = int(camera_source)
        except ValueError:
            source = camera_source
        
        cap = cv2.VideoCapture(source)
        
        if not cap.isOpened():
            print(f"❌ Failed to open camera: {camera_source}")
            return
        
        last_process_time = 0
        frame_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    print(f"⚠️  Camera feed ended: {camera_source}")
                    break
                
                current_time = time.time()
                frame_count += 1
                
                # Process frame at specified sample rate
                if current_time - last_process_time >= frame_sample_rate:
                    last_process_time = current_time
                    
                    print(f"🔍 Processing frame {frame_count} from camera {camera_id}...")
                    
                    # Run detection on frame
                    detection_result = self.yolo_detector.detect_frame(frame)
                    
                    # Run Gemini analysis
                    gemini_analysis = await self.gemini_reasoner.analyze_safety(detection_result)
                    
                    # Verify results
                    verified_result = self.verifier.verify(detection_result, gemini_analysis)
                    
                    # Prepare result for WebSocket broadcast
                    result = {
                        "camera_id": camera_id,
                        "timestamp": datetime.now().isoformat(),
                        "compliance_score": verified_result["compliance_score"],
                        "risk_level": verified_result["risk_level"],
                        "violations": verified_result["violations"],
                        "detections": {
                            "workers": detection_result["workers"],
                            "helmets": detection_result["helmets"],
                            "vests": detection_result["vests"],
                            "gloves": detection_result["gloves"],
                            "hazards": detection_result["hazards"]
                        },
                        "frame_number": frame_count
                    }
                    
                    # Call callback with result
                    if callback:
                        await callback(result)
                    
                    # Alert on critical violations
                    if verified_result["risk_level"] == "CRITICAL":
                        print(f"🚨 CRITICAL VIOLATION detected on camera {camera_id}!")
                
                # Small delay to prevent overwhelming CPU
                await asyncio.sleep(0.01)
        
        except asyncio.CancelledError:
            print(f"⏹️  Stopping camera monitoring: {camera_source}")
        finally:
            cap.release()
    
    def get_active_cameras(self) -> Dict[int, Dict[str, Any]]:
        """Get status of all active cameras"""
        return self.active_cameras
    
    async def process_video_file(
        self,
        video_path: str,
        frame_sample_rate: int = 30
    ) -> list:
        """
        Process entire video file
        
        Args:
            video_path: Path to video file
            frame_sample_rate: Process every Nth frame
            
        Returns:
            List of analysis results
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")
        
        results = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            frame_count += 1
            
            # Process every Nth frame
            if frame_count % frame_sample_rate == 0:
                detection_result = self.yolo_detector.detect_frame(frame)
                gemini_analysis = await self.gemini_reasoner.analyze_safety(detection_result)
                verified_result = self.verifier.verify(detection_result, gemini_analysis)
                
                results.append({
                    "frame": frame_count,
                    "timestamp": frame_count / cap.get(cv2.CAP_PROP_FPS),
                    "compliance_score": verified_result["compliance_score"],
                    "violations": verified_result["violations"]
                })
        
        cap.release()
        
        return results


if __name__ == "__main__":
    print("✅ Camera Service module loaded")
