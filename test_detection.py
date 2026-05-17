#!/usr/bin/env python3
"""
Test script to verify drone detection with bounding boxes and alerts
"""

import requests
import time
import json

def test_detection_system():
    """Test the detection system with API calls"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing SkyFenceAI Detection System...")
    
    # Test 1: Check system status
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        status = response.json()
        print(f"✅ System Status: {status}")
        
        if not status.get('model_loaded'):
            print("❌ Model not loaded!")
            return False
            
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return False
    
    # Test 2: Start detection
    print("\n🔍 Starting detection...")
    try:
        response = requests.post(f"{base_url}/start_detection", 
                               headers={'Content-Type': 'application/json'}, timeout=5)
        result = response.json()
        print(f"✅ Detection started: {result}")
    except Exception as e:
        print(f"❌ Error starting detection: {e}")
        return False
    
    # Test 3: Monitor for drone detection
    print("\n👀 Monitoring for drone detection (30 seconds)...")
    print("📹 Make sure you have uploaded a video with drones!")
    print("🎯 Watch for:")
    print("   - Red bounding boxes around detected drones")
    print("   - 'DETECTION ACTIVE' text on video")
    print("   - Audio alerts when drones are detected")
    print("   - Console messages showing detection confidence")
    
    detection_count = 0
    for i in range(30):  # Monitor for 30 seconds
        try:
            response = requests.get(f"{base_url}/status", timeout=2)
            status = response.json()
            
            if status.get('drone_detected'):
                detection_count += 1
                print(f"🚁 Drone detected! (Detection #{detection_count})")
            
            print(f"⏱️  {i+1}/30 - Detection: {'ACTIVE' if status.get('detection_running') else 'INACTIVE'} | Drone: {'YES' if status.get('drone_detected') else 'NO'}")
            time.sleep(1)
            
        except Exception as e:
            print(f"⚠️  Error monitoring: {e}")
            time.sleep(1)
    
    # Test 4: Stop detection
    print("\n⏹️ Stopping detection...")
    try:
        response = requests.post(f"{base_url}/stop_detection", 
                               headers={'Content-Type': 'application/json'}, timeout=5)
        result = response.json()
        print(f"✅ Detection stopped: {result}")
    except Exception as e:
        print(f"❌ Error stopping detection: {e}")
    
    print(f"\n📊 Summary:")
    print(f"   - Total detections: {detection_count}")
    print(f"   - System working: {'✅ YES' if detection_count > 0 else '❌ NO'}")
    
    if detection_count == 0:
        print("\n💡 Tips:")
        print("   1. Make sure you uploaded a video with drones")
        print("   2. Check that detection is started in the web interface")
        print("   3. Look at the console output for detection messages")
        print("   4. Check the video feed for bounding boxes")
    
    return detection_count > 0

if __name__ == "__main__":
    test_detection_system()

