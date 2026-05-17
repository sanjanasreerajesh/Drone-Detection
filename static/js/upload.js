// Upload page functionality
document.addEventListener('DOMContentLoaded', function() {
    const fileUploadArea = document.getElementById('fileUploadArea');
    const videoFile = document.getElementById('videoFile');
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const submitBtn = document.getElementById('submitBtn');
    const uploadForm = document.querySelector('.upload-form');

    // File upload area click handler
    fileUploadArea.addEventListener('click', () => {
        videoFile.click();
    });

    // File selection handler
    videoFile.addEventListener('change', handleFileSelect);

    // Drag and drop handlers
    fileUploadArea.addEventListener('dragover', handleDragOver);
    fileUploadArea.addEventListener('dragleave', handleDragLeave);
    fileUploadArea.addEventListener('drop', handleDrop);

    // Form submission handler
    uploadForm.addEventListener('submit', handleFormSubmit);

    function handleFileSelect(event) {
        const file = event.target.files[0];
        if (file) {
            validateAndDisplayFile(file);
        }
    }

    function handleDragOver(event) {
        event.preventDefault();
        fileUploadArea.classList.add('dragover');
    }

    function handleDragLeave(event) {
        event.preventDefault();
        fileUploadArea.classList.remove('dragover');
    }

    function handleDrop(event) {
        event.preventDefault();
        fileUploadArea.classList.remove('dragover');
        
        const files = event.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            if (file.type.startsWith('video/')) {
                videoFile.files = files;
                validateAndDisplayFile(file);
            } else {
                showError('Please select a video file.');
            }
        }
    }

    function validateAndDisplayFile(file) {
        // Check file type
        const allowedTypes = ['video/mp4', 'video/avi', 'video/mov', 'video/mkv', 'video/wmv', 'video/flv'];
        if (!allowedTypes.includes(file.type)) {
            showError('Please select a valid video file (MP4, AVI, MOV, MKV, WMV, or FLV).');
            return;
        }

        // Check file size (500MB limit)
        const maxSize = 500 * 1024 * 1024; // 500MB
        if (file.size > maxSize) {
            showError('File size too large. Please select a file smaller than 500MB.');
            return;
        }

        // Display file info
        fileName.textContent = file.name;
        fileUploadArea.style.display = 'none';
        fileInfo.style.display = 'flex';
        submitBtn.disabled = false;

        // Show success message
        showSuccess(`File selected: ${file.name}`);
    }

    function removeFile() {
        videoFile.value = '';
        fileUploadArea.style.display = 'block';
        fileInfo.style.display = 'none';
        submitBtn.disabled = true;
    }

    function handleFormSubmit(event) {
        event.preventDefault();
        
        const file = videoFile.files[0];
        if (!file) {
            showError('Please select a file to upload.');
            return;
        }

        // Show loading state
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Uploading...';
        submitBtn.disabled = true;

        // Create form data
        const formData = new FormData();
        formData.append('video', file);

        // Upload file
        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (response.ok) {
                return response.text();
            } else {
                throw new Error('Upload failed');
            }
        })
        .then(data => {
            showSuccess('Video uploaded successfully! Redirecting...');
            setTimeout(() => {
                window.location.href = '/';
            }, 2000);
        })
        .catch(error => {
            console.error('Upload error:', error);
            showError('Upload failed. Please try again.');
            submitBtn.innerHTML = '<i class="fas fa-upload"></i> Upload Video';
            submitBtn.disabled = false;
        });
    }

    function showError(message) {
        showNotification(message, 'error');
    }

    function showSuccess(message) {
        showNotification(message, 'success');
    }

    function showNotification(message, type = 'info') {
        // Remove existing notifications
        const existingNotifications = document.querySelectorAll('.flash-message');
        existingNotifications.forEach(notification => notification.remove());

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
});

// Make removeFile function globally available
window.removeFile = function() {
    const videoFile = document.getElementById('videoFile');
    const fileUploadArea = document.getElementById('fileUploadArea');
    const fileInfo = document.getElementById('fileInfo');
    const submitBtn = document.getElementById('submitBtn');
    
    videoFile.value = '';
    fileUploadArea.style.display = 'block';
    fileInfo.style.display = 'none';
    submitBtn.disabled = true;
};

