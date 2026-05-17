import cv2
import numpy as np
import onnxruntime as ort
from flask import Flask, render_template, Response, jsonify, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import threading
import time
import os
import winsound  # For Windows alert sound
import pygame  # For better audio support

app = Flask(__name__)
app.config['SECRET_KEY'] = 'drone_detection_secret_key'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size

ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv'}

model = None
video_capture = None
drone_detected = False
detection_lock = threading.Lock()
current_video_path = None
is_detection_running = False
alert_sound_loaded = False
custom_alert_sound = None
is_video_paused = False  

def load_model():
    global model
    try:
        model = ort.InferenceSession('best.onnx', providers=['CPUExecutionProvider'])
        print("✅ YOLO model loaded successfully")
        return True
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return False

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_video(video_path=None):
    global video_capture, current_video_path
    try:
        if video_path:
            current_video_path = video_path
        if not current_video_path:
            print("❌ Error: No video path provided")
            return False
            
        video_capture = cv2.VideoCapture(current_video_path)
        if not video_capture.isOpened():
            print(f"❌ Error: Could not open video file: {current_video_path}")
            return False
        print(f"✅ Video capture initialized: {current_video_path}")
        return True
    except Exception as e:
        print(f"❌ Error initializing video: {e}")
        return False

def detect_drones(frame):
    global model, drone_detected
    
    if model is None:
        return frame, False
    
    try:
        input_shape = (640, 640)  
        frame_resized = cv2.resize(frame, input_shape)
        frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
        frame_normalized = frame_rgb.astype(np.float32) / 255.0
        frame_input = np.transpose(frame_normalized, (2, 0, 1))
        frame_input = np.expand_dims(frame_input, axis=0)
        
        
        input_name = model.get_inputs()[0].name
        outputs = model.run(None, {input_name: frame_input})
        
       
        detections = outputs[0][0]  
        
        
        frame_with_boxes = frame.copy()
        current_drone_detected = False
        
       
        h, w = frame.shape[:2]
        
        for detection in detections:
            x_center, y_center, width, height, conf, class_id = detection
            
            if conf > 0.3: 
                x1 = int((x_center - width/2) * w / input_shape[0])
                y1 = int((y_center - height/2) * h / input_shape[1])
                x2 = int((x_center + width/2) * w / input_shape[0])
                y2 = int((y_center + height/2) * h / input_shape[1])
                
                # Ensure coordinates are within frame bounds
                x1 = max(0, min(x1, w))
                y1 = max(0, min(y1, h))
                x2 = max(0, min(x2, w))
                y2 = max(0, min(y2, h))
                
                # Draw bounding box if valid
                if x2 > x1 and y2 > y1 and conf >= 0.20:
                    # Clear, thick red box
                    cv2.rectangle(frame_with_boxes, (x1, y1), (x2, y2), (0, 0, 255), 4)
                    # Label
                    label = f'DRONE: {conf:.2f}'
                    cv2.putText(frame_with_boxes, label, (x1, max(20, y1-10)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    current_drone_detected = True
                    print(f"Drone detected conf={conf:.2f} class={int(class_id)}")
        
        # Add alert text overlay when drone is detected
        if current_drone_detected:
            # Large alert text at top of frame
            alert_text = "ALERT: DRONE DETECTED!"
            text_size = cv2.getTextSize(alert_text, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)[0]
            text_x = (frame_with_boxes.shape[1] - text_size[0]) // 2
            text_y = 60
            
            # Draw background rectangle for text
            cv2.rectangle(frame_with_boxes, (text_x - 10, text_y - 40), 
                         (text_x + text_size[0] + 10, text_y + 10), (0, 0, 255), -1)
            
            # Draw alert text
            cv2.putText(frame_with_boxes, alert_text, (text_x, text_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
        
        # Update global drone detection status
        with detection_lock:
            drone_detected = current_drone_detected
        
        return frame_with_boxes, current_drone_detected
        
    except Exception as e:
        print(f"❌ Detection error: {e}")
        return frame, False
     

def load_alert_sound():
    """Load custom alert sound if available"""
    global alert_sound_loaded, custom_alert_sound
    try:
        # Initialize pygame mixer with better settings
        pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        
        # Look for custom alert sound files
        alert_files = ['alert.wav', 'alert.mp3', 'drone_alert.wav', 'drone_alert.mp3', 'siren.wav', 'siren.mp3']
        
        for alert_file in alert_files:
            if os.path.exists(alert_file):
                try:
                    # Load as sound object instead of music
                    custom_alert_sound = pygame.mixer.Sound(alert_file)
                    alert_sound_loaded = True
                    print(f"✅ Custom alert sound loaded: {alert_file}")
                    return True
                except Exception as e:
                    print(f"⚠️ Could not load {alert_file}: {e}")
                    continue
        
        print("ℹ️ No custom alert sound found, using system beeps")
        return False
        
    except Exception as e:
        print(f"❌ Error loading alert sound: {e}")
        return False

def play_alert_sound():
    """Play alert sound when drone is detected"""
    try:
        print("🔊 Playing alert sound...")
        
        # Try to play custom sound first
        if alert_sound_loaded and custom_alert_sound is not None:
            try:
                custom_alert_sound.play()
                print("🔊 Custom alert sound played!")
                return
            except Exception as e:
                print(f"⚠️ Custom sound failed, using fallback: {e}")
        
        # Fallback to enhanced system beeps
        print("🔊 Playing enhanced system alert...")
        
        # Create a more attention-grabbing alert sequence
        # Siren-like pattern: high-low-high-low with increasing intensity
        
        # First siren cycle
        for i in range(3):
            winsound.Beep(1200, 150)  # High tone
            time.sleep(0.05)
            winsound.Beep(800, 150)   # Low tone
            time.sleep(0.05)
        
        # Brief pause
        time.sleep(0.1)
        
        # Second siren cycle (higher pitch)
        for i in range(3):
            winsound.Beep(1400, 120)  # Higher tone
            time.sleep(0.03)
            winsound.Beep(900, 120)   # Low tone
            time.sleep(0.03)
        
        # Final attention-grabbing sequence
        time.sleep(0.1)
        winsound.Beep(1600, 200)  # Very high
        time.sleep(0.05)
        winsound.Beep(1000, 200)  # Medium
        time.sleep(0.05)
        winsound.Beep(1800, 300)  # Highest - long tone
        
        print("🔊 Enhanced alert sound completed!")
        
    except Exception as e:
        print(f"❌ Could not play alert sound: {e}")
        # Fallback: print to console with more emphasis
        print("🚨🚨🚨 DRONE ALERT! DRONE ALERT! 🚨🚨🚨")
        print("🚨🚨🚨 DRONE ALERT! DRONE ALERT! 🚨🚨🚨")
        print("🚨🚨🚨 DRONE ALERT! DRONE ALERT! 🚨🚨🚨")

def generate_frames():
    global video_capture, drone_detected, is_detection_running

    while True:
        if video_capture is None:
            placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(placeholder, "No video loaded", (200, 240),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            ret, buffer = cv2.imencode('.jpg', placeholder, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if ret:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            time.sleep(1)
            continue

        success, frame = video_capture.read()
        if not success:
            video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        if is_detection_running:
            processed_frame, frame_drone_detected = detect_drones(frame)
            cv2.putText(processed_frame, "DETECTION ACTIVE", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            if frame_drone_detected and not drone_detected:
                threading.Thread(target=play_alert_sound, daemon=True).start()
            with detection_lock:
                drone_detected = frame_drone_detected
        else:
            processed_frame = frame
            cv2.putText(processed_frame, "DETECTION INACTIVE", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        ret, buffer = cv2.imencode('.jpg', processed_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret:
            continue
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        time.sleep(0.033)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/status')
def status():
    with detection_lock:
        return jsonify({
            'drone_detected': drone_detected and video_capture is not None,
            'model_loaded': model is not None,
            'video_loaded': video_capture is not None and current_video_path is not None,
            'detection_running': is_detection_running and video_capture is not None
        })

@app.route('/reset_video')
def reset_video():
    global video_capture
    if video_capture:
        video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
    return jsonify({'status': 'Video reset'})

@app.route('/upload', methods=['GET', 'POST'])
def upload_video():
    if request.method == 'POST':
        # Check if file was uploaded
        if 'video' not in request.files:
            flash('No video file selected')
            return redirect(request.url)
        
        file = request.files['video']
        
       
        if file.filename == '':
            flash('No video file selected')
            return redirect(request.url)
        
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            
            
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
           
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            
            if init_video(file_path):
                flash(f'Video uploaded successfully: {filename}')
                print(f"📹 New video loaded: {file_path}")
            else:
                flash('Error loading uploaded video')
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload MP4, AVI, MOV, MKV, WMV, or FLV files.')
            return redirect(request.url)
        
    return render_template('upload.html')

@app.route('/upload_page')
def upload_page():
    return render_template('upload.html')

@app.route('/start_detection', methods=['POST'])
def start_detection():
    global is_detection_running
    if video_capture is None:
        return jsonify({'status': 'Error: No video loaded. Please upload a video first.'})
    
    is_detection_running = True
    print("🔍 Drone detection started")
    return jsonify({'status': 'Detection started'})

@app.route('/stop_detection', methods=['POST'])
def stop_detection():
    global is_detection_running, drone_detected
    is_detection_running = False
    
    # Reset drone detection status
    with detection_lock:
        drone_detected = False
    
    print("⏹️ Drone detection stopped")
    print("🔄 Detection status reset - no more drone alerts")
    return jsonify({'status': 'Detection stopped'})

@app.route('/pause_video', methods=['POST'])
def pause_video():
    global is_video_paused
    is_video_paused = True
    print("⏸️ Video paused")
    return jsonify({'status': 'Video paused'})

@app.route('/resume_video', methods=['POST'])
def resume_video():
    global is_video_paused
    is_video_paused = False
    print("▶️ Video resumed")
    return jsonify({'status': 'Video resumed'})

@app.route('/play_video', methods=['POST'])
def play_video():
    # Video playback is handled by the frontend
    return jsonify({'status': 'Video playing'})

@app.route('/test_alert', methods=['POST'])
def test_alert():
    """Test the alert sound system"""
    try:
        threading.Thread(target=play_alert_sound, daemon=True).start()
        return jsonify({'status': 'Alert test triggered'})
    except Exception as e:
        return jsonify({'status': f'Error: {str(e)}'})

if __name__ == '__main__':
    print("🚁 Starting SkyFenceAI - Advanced Drone Detection System...")
    
    # Load model
    if not load_model():
        print("❌ Failed to load model. Exiting...")
        exit(1)
    
    # Load alert sound
    load_alert_sound()
    
    # Create uploads directory if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    print("✅ System ready! Starting Flask server...")
    print("🌐 Open http://localhost:5000 in your browser")
    print("📁 Upload videos to start drone detection")
    print("🔊 Alert sound system loaded")
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)