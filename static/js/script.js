// Global variables
let isVideoLoaded = false;
let isDetectionActive = false;
let detectionInterval = null;
let alertSound = null;

// DOM helpers (guard against missing elements on some pages)
const $ = (id) => document.getElementById(id);

// DOM elements (lazy via helper to avoid null errors)
let uploadBtn, fileInput, videoPlaceholder, videoPlayer, videoStream,
    playBtn, pauseBtn, detectBtn, testAlertBtn, statusText,
    detectionStatus, alertNotification;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Resolve elements at runtime (prevents null access if not present)
    uploadBtn = $('uploadBtn');
    fileInput = $('fileInput');
    videoPlaceholder = $('videoPlaceholder');
    videoPlayer = $('videoPlayer');
    videoStream = $('videoStream');
    playBtn = $('playBtn');
    pauseBtn = $('pauseBtn');
    detectBtn = $('detectBtn');
    testAlertBtn = $('testAlertBtn');
    statusText = $('statusText');
    detectionStatus = $('detectionStatus');
    alertNotification = $('alertNotification');

    initializeApp();
    setupEventListeners();
    checkSystemStatus();
});

// Reset video stream to ensure fresh start
function resetVideoStream() {
    if (videoStream) {
        // Clear the video stream source with cache busting
        videoStream.src = '';
        videoStream.load();
        
        // Reset video state
        isVideoLoaded = false;
        isDetectionActive = false;
        
        // Reset UI elements
        if (statusText) {
            statusText.textContent = 'Ready to upload video';
        }
        
        // Hide video player and show placeholder
        if (videoPlayer) {
            videoPlayer.style.display = 'none';
        }
        if (videoPlaceholder) {
            videoPlaceholder.style.display = 'block';
        }
        
        // Disable control buttons
        disableControlButtons();
        
        // Stop any running detection
        if (detectionInterval) {
            clearInterval(detectionInterval);
            detectionInterval = null;
        }
        
        console.log('🔄 Video stream reset - ready for new upload');
    }
}

// Function to start video stream with cache busting
function startVideoStream() {
    if (videoStream) {
        // Add timestamp to prevent caching
        const timestamp = new Date().getTime();
        videoStream.src = `/video_feed?t=${timestamp}`;
        videoStream.load();
        console.log('🎥 Video stream started with cache busting');
    }
}

function initializeApp() {
    // Create alert sound
    alertSound = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIG2m98OScTgwOUarm7blmGgU5k9n1unEiBS13yO/eizEIHWq+8+OWT');
    
    // Check if video is already loaded
    if (videoStream.src) {
        showVideoPlayer();
    }
}

function setupEventListeners() {
    // Upload button
    uploadBtn.addEventListener('click', () => {
        window.location.href = '/upload_page';
    });

    // Control buttons
    playBtn.addEventListener('click', playVideo);
    pauseBtn.addEventListener('click', pauseVideo);
    detectBtn.addEventListener('click', toggleDetection);
    testAlertBtn.addEventListener('click', testAlert);

    // Alert notification auto-hide after 5 seconds
    if (alertNotification) {
        alertNotification.addEventListener('animationend', () => {
            setTimeout(() => {
                alertNotification.style.display = 'none';
            }, 5000);
        });
    }
}

function checkSystemStatus() {
    fetch('/status')
        .then(response => response.json())
        .then(data => {
            updateStatus(data);
            
            if (data.video_loaded && !isVideoLoaded) {
                showVideoPlayer();
            }
            
            if (data.drone_detected) {
                showDroneAlert();
            }
        })
        .catch(error => {
            console.error('Error checking status:', error);
            statusText.textContent = 'Connection error';
        });
}

function updateStatus(data) {
    if (data.model_loaded && data.video_loaded) {
        statusText.textContent = 'System ready - Video loaded';
        enableControls();
    } else if (data.model_loaded) {
        statusText.textContent = 'Model loaded - Ready to upload video';
        disableControls();
    } else {
        statusText.textContent = 'Loading model...';
        disableControls();
    }
}

function showVideoPlayer() {
    videoPlaceholder.style.display = 'none';
    videoPlayer.style.display = 'block';
    isVideoLoaded = true;
    enableControls();
    statusText.textContent = 'Video loaded - Ready for detection';
    
    // Start video stream with cache busting
    startVideoStream();
}

function enableControls() {
    playBtn.disabled = false;
    pauseBtn.disabled = false;
    detectBtn.disabled = false;
}

function disableControls() {
    playBtn.disabled = true;
    pauseBtn.disabled = true;
    detectBtn.disabled = true;
}

function playVideo() {
    fetch('/resume_video', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            statusText.textContent = 'Video playing...';
            playBtn.style.display = 'none';
            pauseBtn.style.display = 'inline-flex';
            showNotification('Video resumed', 'info');
        })
        .catch(error => {
            showNotification('Error resuming video', 'error');
        });
}

function pauseVideo() {
    fetch('/pause_video', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            statusText.textContent = 'Video paused';
            pauseBtn.style.display = 'none';
            playBtn.style.display = 'inline-flex';
            showNotification('Video paused', 'info');
        })
        .catch(error => {
            showNotification('Error pausing video', 'error');
        });
}

function toggleDetection() {
    if (!isDetectionActive) {
        startDetection();
    } else {
        stopDetection();
    }
}

function startDetection() {
    // Check if video is loaded first
    if (!isVideoLoaded) {
        showNotification('Please upload a video first!', 'error');
        return;
    }
    
    isDetectionActive = true;
    detectBtn.innerHTML = '<i class="fas fa-stop"></i><span>Stop Detection</span>';
    detectBtn.style.background = 'linear-gradient(135deg, #e74c3c 0%, #c0392b 100%)';
    detectionStatus.style.display = 'flex';
    statusText.textContent = 'Detection active - Monitoring for drones...';
    
    // Start detection on backend
    fetch('/start_detection', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        console.log('Detection started:', data);
        if (data.status.includes('Error')) {
            showNotification(data.status, 'error');
            stopDetection();
            return;
        }
        // Start checking for drone detection
        detectionInterval = setInterval(checkForDrones, 1000);
        showNotification('Drone detection started', 'success');
    })
    .catch(error => {
        console.error('Error starting detection:', error);
        showNotification('Error starting detection', 'error');
        // Revert button state
        stopDetection();
    });
}

function stopDetection() {
    isDetectionActive = false;
    detectBtn.innerHTML = '<i class="fas fa-search"></i><span>Start Detection</span>';
    detectBtn.style.background = 'linear-gradient(135deg, #e74c3c 0%, #c0392b 100%)';
    detectionStatus.style.display = 'none';
    statusText.textContent = 'Detection stopped';
    
    if (detectionInterval) {
        clearInterval(detectionInterval);
        detectionInterval = null;
    }
    
    // Stop detection on backend
    fetch('/stop_detection', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        console.log('Detection stopped:', data);
        showNotification('Drone detection stopped', 'info');
    })
    .catch(error => {
        console.error('Error stopping detection:', error);
        showNotification('Error stopping detection', 'error');
    });
}

function checkForDrones() {
    fetch('/status')
        .then(response => response.json())
        .then(data => {
            if (data.drone_detected) {
                showDroneAlert();
            }
        })
        .catch(error => {
            console.error('Error checking drone status:', error);
        });
}

function showDroneAlert() {
    // Show non-blocking notification
    alertNotification.style.display = 'block';
    
    // Play alert sound
    if (alertSound) {
        alertSound.play().catch(e => console.log('Could not play alert sound:', e));
    }
    
    // Show notification
    showNotification('🚨 DRONE DETECTED!', 'error');
    
    // Update status
    statusText.textContent = 'ALERT: Drone detected in restricted area!';
    statusText.style.color = '#e74c3c';
    statusText.style.fontWeight = 'bold';
    
    // Flash the detection status
    detectionStatus.style.animation = 'pulse 0.5s infinite';
    setTimeout(() => {
        detectionStatus.style.animation = '';
    }, 3000);
    
    // Auto-hide notification after 5 seconds
    setTimeout(() => {
        alertNotification.style.display = 'none';
    }, 5000);
}

function testAlert() {
    console.log('Testing alert sound...');
    fetch('/test_alert', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        console.log('Alert test result:', data);
        showNotification('Alert sound test triggered! Check your speakers.', 'info');
    })
    .catch(error => {
        console.error('Error testing alert:', error);
        showNotification('Error testing alert sound', 'error');
    });
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `flash-message ${type}`;
    notification.textContent = message;
    
    // Add to page
    let flashContainer = document.querySelector('.flash-messages');
    if (!flashContainer) {
        flashContainer = document.createElement('div');
        flashContainer.className = 'flash-messages';
        document.body.appendChild(flashContainer);
    }
    
    flashContainer.appendChild(notification);
    
    // Remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Video stream error handling
videoStream.addEventListener('error', function() {
    console.error('Video stream error');
    statusText.textContent = 'Error loading video stream';
    showNotification('Error loading video stream', 'error');
});

// Video stream load handling
videoStream.addEventListener('load', function() {
    console.log('Video stream loaded');
    statusText.textContent = 'Video stream connected';
});

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    if (e.code === 'Space' && isVideoLoaded) {
        e.preventDefault();
        if (playBtn.style.display !== 'none') {
            playVideo();
        } else {
            pauseVideo();
        }
    } else if (e.code === 'KeyD' && isVideoLoaded) {
        e.preventDefault();
        toggleDetection();
    } else if (e.code === 'Escape') {
        if (alertModal.style.display === 'flex') {
            alertModal.style.display = 'none';
        }
    }
});

// Auto-refresh status every 5 seconds
setInterval(checkSystemStatus, 5000);

// Handle page visibility change
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        // Page is hidden, reduce frequency of status checks
        if (detectionInterval) {
            clearInterval(detectionInterval);
            detectionInterval = setInterval(checkForDrones, 5000);
        }
    } else {
        // Page is visible, resume normal frequency
        if (detectionInterval) {
            clearInterval(detectionInterval);
            detectionInterval = setInterval(checkForDrones, 1000);
        }
    }
});
