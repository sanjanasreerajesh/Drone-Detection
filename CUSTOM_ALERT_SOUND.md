# 🔊 Custom Alert Sound Setup

## How to Add Your Own Alert Sound

You can now use your own custom alert sound! Here's how:

### 1. **Supported File Formats:**
- `.wav` (recommended)
- `.mp3`

### 2. **Supported File Names:**
Place your alert sound file in the main project folder with one of these names:
- `alert.wav`
- `alert.mp3`
- `drone_alert.wav`
- `drone_alert.mp3`
- `siren.wav`
- `siren.mp3`

### 3. **How to Add Your Sound:**

1. **Find or create an alert sound** (siren, alarm, beep, etc.)
2. **Rename it** to one of the supported names above
3. **Place it** in the same folder as `app.py`
4. **Restart** your SkyFenceAI system

### 4. **Example:**
```
drone/
├── app.py
├── best.onnx
├── alert.wav          ← Your custom sound here
├── templates/
├── static/
└── ...
```

### 5. **What Happens:**
- ✅ **Custom sound found**: Your sound will play when drones are detected
- ❌ **No custom sound**: System will use enhanced beep sounds
- 🔄 **Automatic detection**: System automatically finds and loads your sound

### 6. **Recommended Sound Types:**
- **Siren sounds** (police, ambulance, fire truck)
- **Alarm beeps** (security system style)
- **Warning tones** (airport, military style)
- **Custom drone alert** (recorded voice saying "Drone detected!")

### 7. **Testing:**
- Click the **"Test Alert"** button on the website
- Upload a video with drones and start detection
- Your custom sound should play when drones are detected!

---

**Note:** The system will automatically detect and use your custom sound file. No configuration needed!

