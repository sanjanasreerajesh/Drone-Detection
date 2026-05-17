#!/usr/bin/env python3
"""
Test script to check alert sound functionality
"""

import requests
import time

def test_alert_sound():
    """Test the alert sound system"""
    base_url = "http://localhost:5000"
    
    print("🔊 Testing SkyFenceAI Alert Sound System...")
    
    # Test 1: Check if server is running
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        return False
    
    # Test 2: Test alert sound directly
    print("\n🔊 Testing alert sound...")
    try:
        response = requests.post(f"{base_url}/test_alert", 
                               headers={'Content-Type': 'application/json'}, timeout=10)
        result = response.json()
        print(f"✅ Alert test result: {result}")
        
        print("🔊 Did you hear the alert sound? (6 beeps total)")
        print("   - If YES: Alert system is working!")
        print("   - If NO: Check your system volume and speakers")
        
    except Exception as e:
        print(f"❌ Error testing alert: {e}")
        return False
    
    # Test 3: Test with detection
    print("\n🔍 Testing alert with detection...")
    print("📹 Make sure you have uploaded a video with drones!")
    
    # Start detection
    try:
        response = requests.post(f"{base_url}/start_detection", 
                               headers={'Content-Type': 'application/json'}, timeout=5)
        print("✅ Detection started")
    except Exception as e:
        print(f"❌ Error starting detection: {e}")
        return False
    
    # Monitor for 10 seconds
    print("👀 Monitoring for 10 seconds...")
    for i in range(10):
        try:
            response = requests.get(f"{base_url}/status", timeout=2)
            status = response.json()
            
            if status.get('drone_detected'):
                print(f"🚁 Drone detected at {i+1}s - Alert should be playing!")
            
            print(f"⏱️  {i+1}/10 - Detection: {'ACTIVE' if status.get('detection_running') else 'INACTIVE'} | Drone: {'YES' if status.get('drone_detected') else 'NO'}")
            time.sleep(1)
            
        except Exception as e:
            print(f"⚠️  Error monitoring: {e}")
            time.sleep(1)
    
    # Stop detection
    try:
        response = requests.post(f"{base_url}/stop_detection", 
                               headers={'Content-Type': 'application/json'}, timeout=5)
        print("✅ Detection stopped")
    except Exception as e:
        print(f"❌ Error stopping detection: {e}")
    
    print("\n📊 Alert Sound Test Complete!")
    print("💡 If you didn't hear any sounds:")
    print("   1. Check your system volume")
    print("   2. Check if speakers/headphones are connected")
    print("   3. Check Windows sound settings")
    print("   4. Look for console messages about alert sounds")
    
    return True

if __name__ == "__main__":
    test_alert_sound()

