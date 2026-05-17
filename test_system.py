#!/usr/bin/env python3
"""
Test script for SkyFenceAI Drone Detection System
This script tests the basic functionality of the system
"""

import os
import sys
import requests
import time

def test_system():
    """Test the basic system functionality"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing SkyFenceAI System...")
    
    # Test 1: Check if server is running
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        print("💡 Make sure to run 'python app.py' first")
        return False
    
    # Test 2: Check system status
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code == 200:
            status = response.json()
            print(f"✅ System status: {status}")
            
            if status.get('model_loaded'):
                print("✅ Model is loaded")
            else:
                print("❌ Model is not loaded")
                
            if status.get('video_loaded'):
                print("✅ Video is loaded")
            else:
                print("ℹ️ No video loaded (upload a video to test detection)")
        else:
            print(f"❌ Status endpoint returned: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Error checking status: {e}")
    
    # Test 3: Check video feed
    try:
        response = requests.get(f"{base_url}/video_feed", timeout=5)
        if response.status_code == 200:
            print("✅ Video feed is working")
        else:
            print(f"❌ Video feed returned: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Error checking video feed: {e}")
    
    # Test 4: Check upload page
    try:
        response = requests.get(f"{base_url}/upload_page", timeout=5)
        if response.status_code == 200:
            print("✅ Upload page is accessible")
        else:
            print(f"❌ Upload page returned: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Error checking upload page: {e}")
    
    print("\n🎉 Basic system tests completed!")
    print("🌐 Open http://localhost:5000 in your browser to use the system")
    print("📁 Upload a video file to test drone detection")
    
    return True

if __name__ == "__main__":
    test_system()

