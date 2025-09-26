#!/usr/bin/env python3
"""
Test script for AI-Powered Study Group Finder
This script tests the backend API endpoints to ensure everything is working correctly.
"""

import requests
import json
import time

API_BASE = "http://127.0.0.1:8000"

def test_health():
    """Test the health endpoint."""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE}/api/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_user_creation():
    """Test user creation."""
    print("\nTesting user creation...")
    try:
        test_user = {
            "email": "test@example.com",
            "password": "testpassword123",
            "name": "Test User"
        }
        response = requests.post(f"{API_BASE}/api/users/", json=test_user)
        if response.status_code == 200:
            print("✅ User creation passed")
            return response.json()
        else:
            print(f"❌ User creation failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ User creation failed: {e}")
        return None

def test_login():
    """Test user login."""
    print("\nTesting user login...")
    try:
        login_data = {
            "username": "test@example.com",
            "password": "testpassword123"
        }
        response = requests.post(f"{API_BASE}/api/auth/login", data=login_data)
        if response.status_code == 200:
            print("✅ Login passed")
            return response.json()
        else:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Login failed: {e}")
        return None

def test_course_creation(token):
    """Test course creation."""
    print("\nTesting course creation...")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        course_data = {
            "course_id": "CS101",
            "name": "Introduction to Computer Science"
        }
        response = requests.post(f"{API_BASE}/api/courses/", headers=headers, json=course_data)
        if response.status_code == 200:
            print("✅ Course creation passed")
            return True
        else:
            print(f"❌ Course creation failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Course creation failed: {e}")
        return False

def test_preferences(token):
    """Test preferences saving."""
    print("\nTesting preferences saving...")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        preferences = {
            "name": "Test User",
            "major": "Computer Science",
            "year": "Junior",
            "learning_style": "visual",
            "availability": [[0]*24 for _ in range(7)]
        }
        response = requests.post(f"{API_BASE}/api/preferences/", headers=headers, json=preferences)
        if response.status_code == 200:
            print("✅ Preferences saving passed")
            return True
        else:
            print(f"❌ Preferences saving failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Preferences saving failed: {e}")
        return False

def test_matching(token):
    """Test matching algorithm."""
    print("\nTesting matching algorithm...")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(f"{API_BASE}/api/matching/run", headers=headers)
        if response.status_code == 200:
            print("✅ Matching algorithm passed")
            return True
        else:
            print(f"❌ Matching algorithm failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Matching algorithm failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 AI-Powered Study Group Finder - Test Suite")
    print("=" * 50)
    
    # Test health
    if not test_health():
        print("\n❌ Backend is not running. Please start the backend first.")
        return
    
    # Test user creation
    user = test_user_creation()
    if not user:
        print("\n❌ User creation failed. Stopping tests.")
        return
    
    # Test login
    auth_data = test_login()
    if not auth_data:
        print("\n❌ Login failed. Stopping tests.")
        return
    
    token = auth_data["access_token"]
    
    # Test course creation
    test_course_creation(token)
    
    # Test preferences
    test_preferences(token)
    
    # Test matching
    test_matching(token)
    
    print("\n" + "=" * 50)
    print("🎉 Test suite completed!")
    print("\nTo use the application:")
    print("1. Start the frontend: streamlit run frontend/app.py")
    print("2. Open http://localhost:8501 in your browser")
    print("3. Login with test@example.com / testpassword123")

if __name__ == "__main__":
    main()
