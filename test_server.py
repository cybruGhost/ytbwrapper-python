# test_server.py - Test if basic API works
import requests
import time

def test_api():
    print("Testing YouTube API Wrapper...")
    print("=" * 50)
    
    # Wait for server to start
    time.sleep(2)
    
    try:
        # Test root endpoint
        response = requests.get("http://localhost:8000/", timeout=5)
        print(f"✓ Root endpoint: {response.status_code}")
        print(f"  Response: {response.json()}")
        
        # Test health endpoint
        response = requests.get("http://localhost:8000/health", timeout=5)
        print(f"✓ Health endpoint: {response.status_code}")
        
        # Test video endpoint
        response = requests.get("http://localhost:8000/api/v1/video/dQw4w9WgXcQ", timeout=10)
        print(f"✓ Video endpoint: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    test_api()