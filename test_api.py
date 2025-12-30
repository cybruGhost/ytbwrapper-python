"""
Quick test for the API
"""
import requests
import json

def test_api():
    base_url = "http://localhost:8000"
    
    print("Testing YouTube API Wrapper...")
    print("=" * 50)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"Health check: {response.status_code}")
        if response.status_code == 200:
            print("✓ API is running")
        else:
            print("✗ API is not responding properly")
    except:
        print("✗ API server is not running")
        print("Start it with: python main.py --server --debug")
        return
    
    # Test video endpoint
    print("\nTesting video endpoint...")
    test_video_id = "dQw4w9WgXcQ"  # Rick Astley - Never Gonna Give You Up
    
    try:
        response = requests.get(f"{base_url}/api/v1/video/{test_video_id}", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                video_data = data.get("data", {})
                print(f"✓ Got video: {video_data.get('title')}")
                print(f"  Channel: {video_data.get('author')}")
                print(f"  Views: {video_data.get('view_count')}")
                print(f"  Duration: {video_data.get('length_seconds')} seconds")
            else:
                print(f"✗ API error: {data.get('detail', 'Unknown error')}")
        else:
            print(f"✗ HTTP error: {response.status_code}")
    except Exception as e:
        print(f"✗ Request failed: {e}")
    
    # Test search endpoint
    print("\nTesting search endpoint...")
    try:
        response = requests.get(
            f"{base_url}/api/v1/search",
            params={"query": "python programming", "max_results": 3},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                results = data.get("results", [])
                print(f"✓ Found {len(results)} videos")
                for i, video in enumerate(results[:3], 1):
                    print(f"  {i}. {video.get('title', 'No title')}")
            else:
                print(f"✗ API error: {data.get('detail', 'Unknown error')}")
        else:
            print(f"✗ HTTP error: {response.status_code}")
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_api()