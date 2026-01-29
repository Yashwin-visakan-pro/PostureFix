// PostureFix Dashboard JavaScript

const API_BASE = 'http://localhost:5000';
const UPDATE_INTERVAL = 1000; // Update every 1 second

// Auto-update dashboard
setInterval(updateDashboard, UPDATE_INTERVAL);

async function updateDashboard() {
    try {
        // Get current posture status
        const postureResponse = await fetch(`${API_BASE}/api/posture/current`);
        const postureData = await postureResponse.json();
        
        if (postureResponse.ok) {
            updateStatusDisplay(postureData);
            updateMetricsDisplay(postureData);
            updateSessionStats(postureData.session);
        }
    } catch (error) {
        console.error('Error updating dashboard:', error);
    }
}

function updateStatusDisplay(data) {
    const metrics = data.metrics;
    if (!metrics) return;
    
    const statusIndicator = document.getElementById('statusIndicator');
    const statusText = document.getElementById('statusText');
    const statusTime = document.getElementById('statusTime');
    
    const state = metrics.state.toLowerCase();
    const isGood = state === 'good';
    
    statusIndicator.className = `status-indicator ${isGood ? 'good' : 'bad'}`;
    statusIndicator.textContent = isGood ? '✓' : '⚠';
    
    statusText.textContent = isGood ? 
        'Good Posture' : 
        state.replace('_', ' ').toUpperCase();
    
    const timestamp = new Date(metrics.timestamp);
    statusTime.textContent = `Last updated: ${timestamp.toLocaleTimeString()}`;
}

function updateMetricsDisplay(data) {
    const metrics = data.metrics;
    if (!metrics) return;
    
    document.getElementById('torsoAngle').textContent = 
        metrics.torso_angle.toFixed(1);
    
    document.getElementById('shoulderDiff').textContent = 
        metrics.shoulder_difference.toFixed(1);
    
    const feedback = data.feedback;
    document.getElementById('feedbackIntensity').textContent = 
        (feedback.intensity * 100).toFixed(0);
}

function updateSessionStats(sessionData) {
    const goodTime = sessionData.good_posture_time;
    const badTime = sessionData.bad_posture_time;
    const totalTime = goodTime + badTime;
    
    document.getElementById('goodPostureTime').textContent = 
        formatTime(goodTime);
    
    document.getElementById('badPostureTime').textContent = 
        formatTime(badTime);
    
    const goodPercent = totalTime > 0 ? (goodTime / totalTime * 100) : 0;
    document.getElementById('goodPosturePercent').textContent = 
        goodPercent.toFixed(1) + '%';
    
    document.getElementById('totalFrames').textContent = 
        sessionData.total_frames;
    
    // Update progress bar
    document.getElementById('progressFill').style.width = 
        goodPercent + '%';
}

async function updateThresholds() {
    try {
        const torsoThreshold = parseFloat(
            document.getElementById('torsoThreshold').value
        );
        const shoulderThreshold = parseFloat(
            document.getElementById('shoulderThreshold').value
        );
        
        const response = await fetch(`${API_BASE}/api/config/thresholds`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                torso_angle_threshold: torsoThreshold,
                shoulder_diff_threshold: shoulderThreshold
            })
        });
        
        if (response.ok) {
            console.log('Thresholds updated successfully');
            alert('Configuration updated!');
        }
    } catch (error) {
        console.error('Error updating thresholds:', error);
        alert('Error updating configuration');
    }
}

// Load initial threshold values
async function loadThresholds() {
    try {
        const response = await fetch(`${API_BASE}/api/config/thresholds`);
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('torsoThreshold').value = 
                data.torso_angle_threshold;
            document.getElementById('shoulderThreshold').value = 
                data.shoulder_diff_threshold;
        }
    } catch (error) {
        console.error('Error loading thresholds:', error);
    }
}

function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}m ${secs}s`;
}

// Load thresholds on page load
window.addEventListener('load', loadThresholds);

// Try to update dashboard immediately
updateDashboard();
