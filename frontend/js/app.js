/**
 * SafeEye AI - Main Application Logic
 * Handles image upload, API communication, and results display
 */

const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const imageUpload = document.getElementById('imageUpload');
const displayImage = document.getElementById('displayImage');
const placeholder = document.getElementById('placeholder');
const loadingOverlay = document.getElementById('loadingOverlay');
const criticalAlert = document.getElementById('criticalAlert');
const alertMessage = document.getElementById('alertMessage');

// Results elements
const complianceScore = document.getElementById('complianceScore');
const complianceStatus = document.getElementById('complianceStatus');
const complianceCard = document.getElementById('complianceCard');
const detectionSummary = document.getElementById('detectionSummary');
const violationsList = document.getElementById('violationsList');
const recommendationsSection = document.getElementById('recommendationsSection');
const recommendationsList = document.getElementById('recommendationsList');

// Detection counts
const workersCount = document.getElementById('workersCount');
const helmetsCount = document.getElementById('helmetsCount');
const vestsCount = document.getElementById('vestsCount');
const glovesCount = document.getElementById('glovesCount');
const hazardsCount = document.getElementById('hazardsCount');
const confidenceScore = document.getElementById('confidenceScore');

/**
 * Handle image upload
 */
imageUpload.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Display uploaded image
    const reader = new FileReader();
    reader.onload = (event) => {
        displayImage.src = event.target.result;
        displayImage.style.display = 'block';
        placeholder.style.display = 'none';
    };
    reader.readAsDataURL(file);

    // Analyze image
    await analyzeImage(file);
});

/**
 * Drag and drop support for image upload
 */
const videoContainer = document.getElementById('videoContainer');

videoContainer.addEventListener('dragover', (e) => {
    e.preventDefault();
    videoContainer.style.borderColor = 'var(--primary-color)';
});

videoContainer.addEventListener('dragleave', () => {
    videoContainer.style.borderColor = 'var(--border-color)';
});

videoContainer.addEventListener('drop', async (e) => {
    e.preventDefault();
    videoContainer.style.borderColor = 'var(--border-color)';

    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (event) => {
            displayImage.src = event.target.result;
            displayImage.style.display = 'block';
            placeholder.style.display = 'none';
        };
        reader.readAsDataURL(file);

        await analyzeImage(file);
    }
});

/**
 * Analyze image using backend API
 */
async function analyzeImage(file) {
    showLoading(true);
    closeAlert();

    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/api/analyze/image`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.statusText}`);
        }

        const result = await response.json();
        displayResults(result);

    } catch (error) {
        console.error('Analysis failed:', error);
        showError('Analysis failed. Please ensure the backend server is running.');
    } finally {
        showLoading(false);
    }
}

/**
 * Display analysis results
 */
function displayResults(result) {
    // Show detection summary
    detectionSummary.style.display = 'block';

    // Update compliance score
    const score = Math.round(result.compliance_score);
    complianceScore.textContent = `${score}%`;
    complianceStatus.textContent = getRiskStatusText(result.risk_level);

    // Color code compliance card
    complianceCard.style.background = getComplianceGradient(score);

    // Update detection counts
    workersCount.textContent = result.detections.workers || 0;
    helmetsCount.textContent = result.detections.helmets || 0;
    vestsCount.textContent = result.detections.vests || 0;
    glovesCount.textContent = result.detections.gloves || 0;
    hazardsCount.textContent = result.detections.hazards || 0;
    confidenceScore.textContent = `${Math.round(result.confidence_score * 100)}%`;

    // Display annotated image with bounding boxes
    if (result.annotated_image) {
        displayImage.src = result.annotated_image;
    }

    // Display violations with RED alerts for critical issues
    displayViolations(result.violations, result.risk_level);

    // Display recommendations
    if (result.recommendations && result.recommendations.length > 0) {
        displayRecommendations(result.recommendations);
    }

    // Show critical alert banner if CRITICAL or HIGH risk
    if (result.risk_level === 'CRITICAL' || result.risk_level === 'HIGH') {
        showCriticalAlert(result.violations, result.risk_level);
    }
}

/**
 * Display violations list with severity-based styling
 */
function displayViolations(violations, riskLevel) {
    if (!violations || violations.length === 0) {
        violationsList.innerHTML = '<div class="no-violations">✅ No violations detected</div>';
        return;
    }

    violationsList.innerHTML = '';

    violations.forEach(violation => {
        const violationEl = document.createElement('div');
        violationEl.className = `violation-item ${violation.severity.toLowerCase()}`;

        violationEl.innerHTML = `
            <div class="violation-header">
                <span class="severity-badge ${violation.severity.toLowerCase()}">${violation.severity}</span>
            </div>
            <div class="violation-description">${violation.description}</div>
            <div class="violation-recommendation">💡 ${violation.recommendation}</div>
        `;

        violationsList.appendChild(violationEl);
    });
}

/**
 * Show CRITICAL ALERT banner in RED
 */
function showCriticalAlert(violations, riskLevel) {
    const criticalViolations = violations.filter(v => v.severity === 'CRITICAL' || v.severity === 'HIGH');

    if (criticalViolations.length === 0) return;

    const message = criticalViolations.map(v => v.description).join(' • ');
    alertMessage.textContent = message;

    criticalAlert.style.display = 'flex';

    // Play alert sound (optional)
    playAlertSound();
}

/**
 * Close critical alert banner
 */
function closeAlert() {
    criticalAlert.style.display = 'none';
}
window.closeAlert = closeAlert;

/**
 * Display recommendations
 */
function displayRecommendations(recommendations) {
    recommendationsSection.style.display = 'block';
    recommendationsList.innerHTML = '';

    recommendations.forEach(rec => {
        const li = document.createElement('li');
        li.textContent = rec;
        recommendationsList.appendChild(li);
    });
}

/**
 * Get compliance gradient based on score
 */
function getComplianceGradient(score) {
    if (score >= 80) {
        return 'linear-gradient(135deg, rgba(40, 167, 69, 0.2), rgba(40, 167, 69, 0.1))';
    } else if (score >= 60) {
        return 'linear-gradient(135deg, rgba(255, 152, 0, 0.2), rgba(255, 152, 0, 0.1))';
    } else if (score >= 40) {
        return 'linear-gradient(135deg, rgba(220, 53, 69, 0.2), rgba(220, 53, 69, 0.1))';
    } else {
        return 'linear-gradient(135deg, rgba(255, 0, 0, 0.3), rgba(255, 0, 0, 0.1))';
    }
}

/**
 * Get risk status text
 */
function getRiskStatusText(riskLevel) {
    const statusMap = {
        'CRITICAL': '❌ CRITICAL - Site Not Safe',
        'HIGH': '⚠️ HIGH RISK - Immediate Action Required',
        'MEDIUM': '⚡ MEDIUM RISK - Violations Detected',
        'LOW': '✅ LOW RISK - Minor Issues'
    };
    return statusMap[riskLevel] || 'Analysis Complete';
}

/**
 * Show/hide loading overlay
 */
function showLoading(show) {
    loadingOverlay.style.display = show ? 'flex' : 'none';
}

/**
 * Show error message
 */
function showError(message) {
    alert(message);
}

/**
 * Play alert sound for critical violations
 */
function playAlertSound() {
    // Create audio context for alert beep
    try {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();

        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);

        oscillator.frequency.value = 800;
        oscillator.type = 'sine';

        gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);

        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.5);
    } catch (e) {
        console.log('Audio not supported');
    }
}

// Initialize
console.log('✅ SafeEye AI Application Loaded');
