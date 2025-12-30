"""
Enhanced API Test Script with support for multiple APIs - FIXED VERSION
"""
import requests
import json
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

class APIProvider(Enum):
    LOCAL = "local"      # Your local API (localhost:8000)
    OMADA = "omada"      # Omada API (yt.omada.cafe)

@dataclass
class APIConfig:
    name: str
    base_url: str
    endpoints: Dict[str, str]
    search_param: str = "query"
    
    def get_endpoint(self, endpoint_name: str) -> str:
        return f"{self.base_url}{self.endpoints.get(endpoint_name, '')}"

class EnhancedAPITester:
    def __init__(self):
        self.configs = {
            APIProvider.LOCAL: APIConfig(
                name="Local API",
                base_url="http://localhost:8000",
                endpoints={
                    "health": "/health",
                    "video": "/api/v1/video/{video_id}",
                    "search": "/api/v1/search",
                    "audio": "/api/v1/audio/{video_id}",
                    "audio_info": "/api/v1/audio/info/{video_id}",
                    "streams": "/api/v1/streams/{video_id}",
                    "comments": "/api/v1/comments/{video_id}",
                    "channel": "/api/v1/channel/{channel_id}",
                    "batch": "/api/v1/batch/videos",
                    "stats": "/stats"
                },
                search_param="query"
            ),
            APIProvider.OMADA: APIConfig(
                name="Omada API",
                base_url="https://yt.omada.cafe/api/v1",
                endpoints={
                    "search": "/search",
                    "video": "/videos/{video_id}",
                    "channel": "/channels/{channel_id}",
                    "playlist": "/playlists/{playlist_id}"
                },
                search_param="q"
            )
        }
    
    def test_api_health(self, provider: APIProvider) -> bool:
        """Test if API is running"""
        config = self.configs[provider]
        
        print(f"\n{'='*60}")
        print(f"Testing {config.name}")
        print(f"URL: {config.base_url}")
        print('='*60)
        
        try:
            if provider == APIProvider.LOCAL:
                response = requests.get(config.get_endpoint("health"), timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    print(f"✓ Health Check: {data.get('status', 'Unknown')}")
                    return True
            else:
                # For Omada, just try to access the base URL
                response = requests.get(config.base_url, timeout=5)
                if response.status_code < 500:
                    print(f"✓ API is accessible")
                    return True
            
            print(f"✗ API not responding properly")
            return False
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection failed: {e}")
            if provider == APIProvider.LOCAL:
                print("  Start your server with: python main.py --server --debug")
            return False
    
    def search_videos(self, provider: APIProvider, query: str, max_results: int = 10) -> List[Dict]:
        """Search videos on both APIs"""
        config = self.configs[provider]
        
        print(f"\n🔍 Searching for: '{query}' on {config.name}")
        
        try:
            if provider == APIProvider.LOCAL:
                params = {
                    config.search_param: query,
                    "max_results": max_results
                }
                response = requests.get(
                    config.get_endpoint("search"),
                    params=params,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        results = data.get("results", [])
                        print(f"✓ Found {len(results)} videos")
                        return results
                    else:
                        print(f"✗ API error: {data.get('detail', 'Unknown error')}")
                else:
                    print(f"✗ HTTP error: {response.status_code}")
            
            elif provider == APIProvider.OMADA:
                params = {config.search_param: query}
                response = requests.get(
                    config.get_endpoint("search"),
                    params=params,
                    timeout=10
                )
                
                if response.status_code == 200:
                    results = response.json()
                    # Filter for video results only
                    video_results = [r for r in results if r.get("type") == "video"]
                    print(f"✓ Found {len(video_results)} videos (out of {len(results)} total items)")
                    return video_results[:max_results]
                else:
                    print(f"✗ HTTP error: {response.status_code}")
        
        except Exception as e:
            print(f"✗ Request failed: {e}")
        
        return []
    
    def get_video_details(self, provider: APIProvider, video_id: str) -> Optional[Dict]:
        """Get video details from API"""
        config = self.configs[provider]
        
        print(f"\n🎬 Getting video details for: {video_id}")
        
        try:
            if provider == APIProvider.LOCAL:
                endpoint = config.get_endpoint("video").format(video_id=video_id)
                response = requests.get(endpoint, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        video_data = data.get("data", {})
                        print(f"✓ Video: {video_data.get('title', 'Unknown')}")
                        print(f"  Channel: {video_data.get('author', 'Unknown')}")
                        
                        # Safely format view count
                        view_count = video_data.get('view_count', 0)
                        if isinstance(view_count, (int, float)):
                            print(f"  Views: {view_count:,}")
                        else:
                            print(f"  Views: {view_count}")
                        
                        print(f"  Duration: {video_data.get('length_seconds', 0)}s")
                        return video_data
                    else:
                        print(f"✗ API error: {data.get('detail', 'Unknown error')}")
                else:
                    print(f"✗ HTTP error: {response.status_code}")
            
            elif provider == APIProvider.OMADA:
                endpoint = config.get_endpoint("video").format(video_id=video_id)
                response = requests.get(endpoint, timeout=10)
                
                if response.status_code == 200:
                    video_data = response.json()
                    print(f"✓ Video: {video_data.get('title', 'Unknown')}")
                    print(f"  Channel: {video_data.get('author', 'Unknown')}")
                    
                    # Safely format view count
                    view_count = video_data.get('viewCount', 0)
                    if isinstance(view_count, (int, float)):
                        print(f"  Views: {view_count:,}")
                    else:
                        print(f"  Views: {view_count}")
                    
                    print(f"  Duration: {video_data.get('lengthSeconds', 0)}s")
                    return video_data
                else:
                    print(f"✗ HTTP error: {response.status_code}")
        
        except Exception as e:
            print(f"✗ Request failed: {e}")
        
        return None
    
    def compare_search_results(self, query: str, max_results: int = 5):
        """Compare search results between local and Omada APIs"""
        print(f"\n{'='*60}")
        print(f"COMPARISON: Search for '{query}'")
        print('='*60)
        
        # Test Local API
        local_results = self.search_videos(APIProvider.LOCAL, query, max_results)
        
        # Test Omada API
        omada_results = self.search_videos(APIProvider.OMADA, query, max_results)
        
        print(f"\n📊 Comparison Summary:")
        print(f"  Local API:  {len(local_results)} results")
        print(f"  Omada API:  {len(omada_results)} results")
        
        # Show top results from each
        if local_results:
            print(f"\n🏆 Top {min(3, len(local_results))} from Local API:")
            for i, video in enumerate(local_results[:3], 1):
                print(f"  {i}. {video.get('title', 'No title')[:60]}...")
                print(f"     ID: {video.get('id', 'N/A')} | Channel: {video.get('author', 'N/A')}")
        
        if omada_results:
            print(f"\n🏆 Top {min(3, len(omada_results))} from Omada API:")
            for i, video in enumerate(omada_results[:3], 1):
                print(f"  {i}. {video.get('title', 'No title')[:60]}...")
                print(f"     ID: {video.get('videoId', 'N/A')} | Channel: {video.get('author', 'N/A')}")
    
    def get_audio_info(self, video_id: str):
        """Get audio stream information (Local API only)"""
        if not self.test_api_health(APIProvider.LOCAL):
            return
        
        config = self.configs[APIProvider.LOCAL]
        
        print(f"\n🎵 Getting audio info for: {video_id}")
        
        try:
            endpoint = config.get_endpoint("audio_info").format(video_id=video_id)
            response = requests.get(endpoint, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    print(f"✓ Audio streams available: {data.get('available_streams', 0)}")
                    
                    if data.get("streams"):
                        print("\n📈 Available audio qualities:")
                        for stream in data["streams"][:3]:  # Show top 3
                            bitrate = stream.get("bitrate", 0)
                            try:
                                bitrate_int = int(bitrate)
                                quality = "High" if bitrate_int > 128000 else "Medium" if bitrate_int > 64000 else "Low"
                                print(f"  • {quality}: {bitrate_int:,} bps ({stream.get('mime_type', 'Unknown')})")
                            except:
                                print(f"  • Unknown: {bitrate} bps ({stream.get('mime_type', 'Unknown')})")
                    
                    if data.get("recommended"):
                        rec = data["recommended"]
                        bitrate = rec.get('bitrate', 0)
                        try:
                            print(f"\n🎯 Recommended stream: {int(bitrate):,} bps")
                        except:
                            print(f"\n🎯 Recommended stream: {bitrate} bps")
                else:
                    print(f"✗ API error: {data.get('detail', 'Unknown error')}")
            else:
                print(f"✗ HTTP error: {response.status_code}")
        
        except Exception as e:
            print(f"✗ Request failed: {e}")
    
    def test_all_endpoints(self):
        """Test all available endpoints on Local API"""
        if not self.test_api_health(APIProvider.LOCAL):
            return
        
        config = self.configs[APIProvider.LOCAL]
        test_video_id = "lLFoLJIXayk"  # NF - FEAR
        test_channel_id = "UCoRR6OLuIZ2-5VxtnQIaN2w"  # NFrealmusic
        
        endpoints_to_test = [
            ("Video Details", config.get_endpoint("video").format(video_id=test_video_id)),
            ("Audio Info", config.get_endpoint("audio_info").format(video_id=test_video_id)),
            ("Streams", config.get_endpoint("streams").format(video_id=test_video_id)),
            ("Stats", config.get_endpoint("stats")),
        ]
        
        print(f"\n🧪 Testing all endpoints on Local API:")
        print('-' * 60)
        
        for name, endpoint in endpoints_to_test:
            try:
                response = requests.get(endpoint, timeout=10)
                if response.status_code == 200:
                    print(f"✓ {name}: {response.status_code}")
                else:
                    print(f"✗ {name}: {response.status_code}")
            except Exception as e:
                print(f"✗ {name}: Failed - {e}")
    
    def benchmark_search(self, query: str, iterations: int = 3):
        """Benchmark search performance"""
        print(f"\n⏱️ Benchmarking search for: '{query}'")
        print('-' * 60)
        
        for provider in [APIProvider.LOCAL, APIProvider.OMADA]:
            config = self.configs[provider]
            
            print(f"\n{config.name}:")
            total_time = 0
            
            for i in range(iterations):
                try:
                    start_time = time.time()
                    
                    if provider == APIProvider.LOCAL:
                        response = requests.get(
                            config.get_endpoint("search"),
                            params={config.search_param: query, "max_results": 5},
                            timeout=15
                        )
                    else:
                        response = requests.get(
                            config.get_endpoint("search"),
                            params={config.search_param: query},
                            timeout=15
                        )
                    
                    elapsed = time.time() - start_time
                    total_time += elapsed
                    
                    status = "✓" if response.status_code == 200 else "✗"
                    print(f"  Run {i+1}: {status} {elapsed:.2f}s ({response.status_code})")
                    
                    time.sleep(0.5)  # Small delay between requests
                    
                except Exception as e:
                    print(f"  Run {i+1}: ✗ Failed - {e}")
            
            if iterations > 0:
                avg_time = total_time / iterations
                print(f"  Average: {avg_time:.2f}s")

def safe_format_number(value):
    """Safely format a number with commas"""
    try:
        if isinstance(value, (int, float)):
            return f"{value:,}"
        elif isinstance(value, str):
            num = float(value) if '.' in value else int(value)
            return f"{num:,}"
        else:
            return str(value)
    except:
        return str(value)

def main():
    """Main test function - FIXED VERSION"""
    tester = EnhancedAPITester()
    
    print("🎬 Enhanced YouTube API Tester")
    print("=" * 60)
    
    # Test Local API first
    if not tester.test_api_health(APIProvider.LOCAL):
        print("\n⚠️  Local API is not running. Starting server...")
        # You could add code here to automatically start the server
        return
    
    # Test Omada API
    tester.test_api_health(APIProvider.OMADA)
    
    # Menu for different tests
    while True:
        print("\n" + "=" * 60)
        print("TEST MENU:")
        print("1. Search videos (Local API)")
        print("2. Search videos (Omada API)")
        print("3. Compare search results (Both APIs)")
        print("4. Get video details")
        print("5. Get audio stream info")
        print("6. Test all endpoints (Local API)")
        print("7. Benchmark search performance")
        print("8. Exit")
        print("=" * 60)
        
        choice = input("\nSelect option (1-8): ").strip()
        
        if choice == "1":
            query = input("Enter search query: ").strip()
            max_results = int(input("Max results (default 10): ") or "10")
            results = tester.search_videos(APIProvider.LOCAL, query, max_results)
            
            if results:
                print("\n📺 Search Results:")
                for i, video in enumerate(results, 1):
                    print(f"{i:2}. {video.get('title', 'No title')[:70]}...")
                    print(f"    ID: {video.get('id', 'N/A')} | Channel: {video.get('author', 'N/A')}")
                    
                    # Safely format view count
                    view_count = video.get('view_count', 0)
                    view_str = safe_format_number(view_count)
                    print(f"    Views: {view_str} | Duration: {video.get('length_seconds', 0)}s")
        
        elif choice == "2":
            query = input("Enter search query: ").strip()
            results = tester.search_videos(APIProvider.OMADA, query)
            
            if results:
                print("\n📺 Search Results:")
                for i, video in enumerate(results, 1):
                    print(f"{i:2}. {video.get('title', 'No title')[:70]}...")
                    print(f"    ID: {video.get('videoId', 'N/A')} | Channel: {video.get('author', 'N/A')}")
                    
                    # Safely format view count
                    view_count = video.get('viewCount', 0)
                    view_str = safe_format_number(view_count)
                    print(f"    Views: {view_str} | Duration: {video.get('lengthSeconds', 0)}s")
        
        elif choice == "3":
            query = input("Enter search query: ").strip()
            max_results = int(input("Max results to compare (default 5): ") or "5")
            tester.compare_search_results(query, max_results)
        
        elif choice == "4":
            video_id = input("Enter video ID: ").strip()
            
            print("\n1. Get from Local API")
            print("2. Get from Omada API")
            print("3. Get from Both")
            source = input("Select source (1-3): ").strip()
            
            if source in ["1", "3"]:
                tester.get_video_details(APIProvider.LOCAL, video_id)
            
            if source in ["2", "3"]:
                tester.get_video_details(APIProvider.OMADA, video_id)
        
        elif choice == "5":
            video_id = input("Enter video ID: ").strip()
            tester.get_audio_info(video_id)
        
        elif choice == "6":
            tester.test_all_endpoints()
        
        elif choice == "7":
            query = input("Enter search query to benchmark: ").strip()
            iterations = int(input("Number of iterations (default 3): ") or "3")
            tester.benchmark_search(query, iterations)
        
        elif choice == "8":
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()