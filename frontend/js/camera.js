/**
 * SafeEye AI - Live Camera Monitoring
 * Handles WebSocket connections, live camera feed, and real-time alerts
 */

const startCameraBtn = document.getElementById('startCameraBtn');
const stopCameraBtn = document.getElementById('stopCameraBtn');
const cameraConfig = document.getElementById('cameraConfig');
const connectCameraBtn = document.getElementById('connectCameraBtn');
const cancelCameraBtn = document.getElementById('cancelCameraBtn');
const cameraSource = document.getElementById('cameraSource');
const monitoringBadge = document.getElementById('monitoringBadge');
const videoCanvas = document.getElementById('videoCanvas');

let websocket = null;
let activeCameraId = null;
let isMonitoring = false;

/**
 * Show camera configuration input
 */
startCameraBtn.addEventListener('click', () => {
    cameraConfig.style.display = 'flex';
    startCameraBtn.style.display = 'none';
});

/**
 * Cancel camera configuration
 */
cancelCameraBtn.addEventListener('click', () => {
    cameraConfig.style.display = 'none';
    startCameraBtn.style.display = 'inline-flex';
});

/**
 * Connect to camera and start monitoring
 */
connectCameraBtn.addEventListener('click', async () => {
    const source = cameraSource.value.trim();

    if (!source) {
        alert('Please enter a camera source');
        return;
    }

    showLoading(true);

    try {
        // Start camera monitoring via API
        const response = await fetch(`${API_BASE_URL}/api/camera/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                camera_name: `Camera ${source}`,
                camera_source: source,
                frame_sample_rate: 5
            })
        });

        if (!response.ok) {
            throw new Error(`Failed to start camera: ${response.statusText}`);
        }

        const result = await response.json();
        activeCameraId = result.camera_id;

        // Connect to WebSocket for real-time updates
        connectWebSocket();

        // Update UI
        cameraConfig.style.display = 'none';
        stopCameraBtn.style.display = 'inline-flex';
        monitoringBadge.classList.add('active');
        monitoringBadge.innerHTML = '<span class="pulse-dot"></span> Live Monitoring';
        isMonitoring = true;

        // Hide placeholder, show canvas
        placeholder.style.display = 'none';
        displayImage.style.display = 'none';
        videoCanvas.style.display = 'block';

        console.log(`📹 Camera monitoring started: ID ${activeCameraId}`);

    } catch (error) {
        console.error('Failed to start camera:', error);
        alert(`Failed to start camera monitoring: ${error.message}\n\nMake sure:\n1. Backend server is running\n2. Camera source is correct (0 for webcam, or RTSP URL)`);
    } finally {
        showLoading(false);
    }
});

/**
 * Stop camera monitoring
 */
stopCameraBtn.addEventListener('click', async () => {
    if (!activeCameraId) return;

    showLoading(true);

    try {
        await fetch(`${API_BASE_URL}/api/camera/stop/${activeCameraId}`, {
            method: 'POST'
        });

        // Disconnect WebSocket
        if (websocket) {
            websocket.close();
            websocket = null;
        }

        // Update UI
        stopCameraBtn.style.display = 'none';
        startCameraBtn.style.display = 'inline-flex';
        monitoringBadge.classList.remove('active');
        monitoringBadge.innerHTML = '<span class="pulse-dot"></span> Standby';
        isMonitoring = false;

        // Show placeholder
        videoCanvas.style.display = 'none';
        placeholder.style.display = 'block';

        activeCameraId = null;

        console.log('⏹️ Camera monitoring stopped');

    } catch (error) {
        console.error('Failed to stop camera:', error);
    } finally {
        showLoading(false);
    }
});

/**
 * Connect to WebSocket for real-time updates
 */
function connectWebSocket() {
    const wsUrl = 'ws://localhost:8000/ws/live';

    websocket = new WebSocket(wsUrl);

    websocket.onopen = () => {
        console.log('✅ WebSocket connected');
    };

    websocket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('📡 Real-time update received:', data);

        // Update detection counts
        if (data.detections) {
            workersCount.textContent = data.detections.workers || 0;
            helmetsCount.textContent = data.detections.helmets || 0;
            vestsCount.textContent = data.detections.vests || 0;
            glovesCount.textContent = data.detections.gloves || 0;
            hazardsCount.textContent = data.detections.hazards || 0;
        }

        // Update compliance score
        const score = Math.round(data.compliance_score || 0);
        complianceScore.textContent = `${score}%`;
        complianceStatus.textContent = getRiskStatusText(data.risk_level);
        complianceCard.style.background = getComplianceGradient(score);

        // Show detection summary
        detectionSummary.style.display = 'block';

        // Display violations
        displayViolations(data.violations || [], data.risk_level);

        // Show critical alert for serious violations
        if (data.risk_level === 'CRITICAL' || data.risk_level === 'HIGH') {
            showCriticalAlert(data.violations || [], data.risk_level);

            // Flash the monitoring badge
            monitoringBadge.style.animation = 'none';
            setTimeout(() => {
                monitoringBadge.style.animation = '';
            }, 10);
        }
    };

    websocket.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
    };

    websocket.onclose = () => {
        console.log('🔌 WebSocket disconnected');

        // Attempt to reconnect if still monitoring
        if (isMonitoring) {
            console.log('🔄 Attempting to reconnect...');
            setTimeout(connectWebSocket, 3000);
        }
    };
}

/**
 * Draw bounding boxes on canvas with RED boxes for violations
 * This would be called when receiving frame data from backend
 */
function drawDetections(imageData, detections, violations) {
    const ctx = videoCanvas.getContext('2d');
    const img = new Image();

    img.onload = () => {
        videoCanvas.width = img.width;
        videoCanvas.height = img.height;

        // Draw image
        ctx.drawImage(img, 0, 0);

        // Draw bounding boxes
        detections.forEach(detection => {
            const [x, y, w, h] = detection.bbox;
            const isViolation = checkIfViolation(detection, violations);

            // Set box color: RED for violations, GREEN for compliant
            ctx.strokeStyle = isViolation ? '#ff0000' : '#00ff00';
            ctx.lineWidth = 3;
            ctx.strokeRect(x, y, w - x, h - y);

            // Draw label with background
            const label = detection.class_name;
            const labelY = y > 20 ? y - 10 : y + 20;

            ctx.fillStyle = isViolation ? '#ff0000' : '#00ff00';
            ctx.fillRect(x, labelY - 15, ctx.measureText(label).width + 10, 20);

            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 14px Inter';
            ctx.fillText(label, x + 5, labelY);
        });
    };

    img.src = imageData;
}

/**
 * Check if detection is a violation (worker without safety equipment)
 */
function checkIfViolation(detection, violations) {
    // Logic to determine if this specific detection represents a violation
    // For example: person detected but no helmet nearby

    if (detection.class_name === 'person') {
        // Check if any violation mentions missing helmet/vest
        return violations.some(v =>
            v.description.toLowerCase().includes('helmet') ||
            v.description.toLowerCase().includes('vest')
        );
    }

    return false;
}

console.log('✅ Camera module loaded');
