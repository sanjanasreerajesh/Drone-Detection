# SkyFenceAI - Advanced Drone Detection System

A real-time drone detection system with a modern web interface that uses YOLO ONNX models to detect drones in uploaded videos.

## Features

- 🎥 **Video Upload**: Upload MP4, AVI, MOV, MKV, WMV, or FLV video files
- 🔍 **Real-time Detection**: Live drone detection using your trained YOLO model
- 🚨 **Alert System**: Visual and audio alerts when drones are detected
- 🎨 **Modern UI**: Beautiful gradient interface with responsive design
- ⚡ **Live Streaming**: Real-time video feed with detection overlays

## Requirements

- Python 3.7+
- OpenCV (`pip install opencv-python`)
- ONNX Runtime (`pip install onnxruntime`)
- Flask (`pip install flask`)
- NumPy (`pip install numpy`)
- Your trained `best.onnx` model file

## Installation

1. **Clone or download this repository**
2. **Install dependencies**:
   ```bash
   pip install opencv-python onnxruntime flask numpy
   ```

3. **Place your trained model**:
   - Make sure your `best.onnx` model file is in the project root directory
   - The model should be trained to detect drones

## Usage

1. **Start the system**:
   ```bash
   python app.py
   ```

2. **Open your browser**:
   - Navigate to `http://localhost:5000`
   - You'll see the SkyFenceAI interface

3. **Upload a video**:
   - Click "Upload Video File" button
   - Select a video file (MP4, AVI, MOV, MKV, WMV, or FLV)
   - Wait for upload to complete

4. **Start detection**:
   - Click "Start Detection" button
   - The system will analyze the video in real-time
   - Red bounding boxes will appear around detected drones
   - Audio alerts will play when drones are detected

## System Architecture

### Backend (Flask)
- **Model Loading**: Loads your trained YOLO ONNX model
- **Video Processing**: Processes uploaded videos frame by frame
- **Detection**: Runs inference on each frame to detect drones
- **Streaming**: Provides live video feed to frontend
- **API Endpoints**: RESTful API for frontend communication

### Frontend (HTML/CSS/JavaScript)
- **Modern UI**: Gradient-based design matching the SkyFenceAI theme
- **Video Player**: Custom video player with controls
- **Real-time Updates**: Live status updates and detection alerts
- **Responsive Design**: Works on desktop and mobile devices

## API Endpoints

- `GET /` - Main interface
- `GET /upload_page` - Video upload page
- `POST /upload` - Upload video file
- `GET /video_feed` - Live video stream
- `GET /status` - System status
- `POST /start_detection` - Start drone detection
- `POST /stop_detection` - Stop drone detection

## File Structure

```
drone/
├── app.py                 # Main Flask application
├── best.onnx             # Your trained YOLO model (place here)
├── templates/
│   ├── index.html        # Main interface
│   └── upload.html       # Upload page
├── static/
│   ├── css/
│   │   └── style.css     # Styling
│   └── js/
│       ├── script.js     # Main JavaScript
│       └── upload.js     # Upload functionality
├── uploads/              # Uploaded videos (created automatically)
├── test_system.py        # System test script
└── README.md            # This file
```

## Testing

Run the test script to verify everything is working:

```bash
python test_system.py
```

## Troubleshooting

### Model Loading Issues
- Ensure `best.onnx` is in the project root
- Check that the model is compatible with ONNX Runtime
- Verify the model was trained for drone detection

### Video Upload Issues
- Check file format (MP4, AVI, MOV, MKV, WMV, FLV)
- Ensure file size is under 500MB
- Check that the uploads directory is writable

### Detection Issues
- Make sure detection is started by clicking "Start Detection"
- Check console for error messages
- Verify the model is properly loaded

## Customization

### Model Configuration
Edit the detection parameters in `app.py`:
```python
if conf > 0.3:  # Confidence threshold
    # Detection logic
```

### UI Customization
Modify `static/css/style.css` to change colors, fonts, or layout.

### Alert Sounds
The system uses Windows system beeps. To customize, modify the `play_alert_sound()` function in `app.py`.

## Performance Tips

- Use smaller video files for faster processing
- Close other applications to free up CPU/GPU resources
- Consider using GPU acceleration for ONNX Runtime if available

## License

This project is for educational and research purposes. Please ensure you have proper permissions for any videos you process.

## Support

For issues or questions:
1. Check the console output for error messages
2. Run the test script to verify system status
3. Ensure all dependencies are properly installed
4. Verify your model file is compatible

---

**SkyFenceAI** - Advanced Drone Detection System 🚁

