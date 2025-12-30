"""
Main API client that orchestrates all operations
"""
from typing import Dict, Any, Optional, List
import asyncio
import concurrent.futures

from config.clients import ClientManager
from core.request_manager import RequestManager
from endpoints.video import VideoEndpoint
from endpoints.search import SearchEndpoint
from endpoints.comments import CommentsEndpoint

# Import optional endpoints
try:
    from endpoints.channel import ChannelEndpoint
    CHANNEL_AVAILABLE = True
except ImportError:
    CHANNEL_AVAILABLE = False
    print("⚠️ ChannelEndpoint not available")

try:
    from endpoints.playlist import PlaylistEndpoint
    PLAYLIST_AVAILABLE = True
except ImportError:
    PLAYLIST_AVAILABLE = False
    print("⚠️ PlaylistEndpoint not available")

class YouTubeAPIClient:
    """Main YouTube API client"""
    
    def __init__(self):
        self.client_manager = ClientManager()
        self.request_manager = RequestManager()
        self.request_manager.client_manager = self.client_manager
        
        # Initialize available endpoints
        self.video = VideoEndpoint(self.request_manager)
        self.search = SearchEndpoint(self.request_manager)
        self.comments = CommentsEndpoint(self.request_manager)
        
        if CHANNEL_AVAILABLE:
            self.channel = ChannelEndpoint(self.request_manager)
        else:
            self.channel = None
            
        if PLAYLIST_AVAILABLE:
            self.playlist = PlaylistEndpoint(self.request_manager)
        else:
            self.playlist = None
        
        # Statistics
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "cache_hits": 0,
            "cache_misses": 0
        }
    
    def get_video(self, video_id: str, **kwargs) -> Dict[str, Any]:
        """Get video details"""
        return self.video.get_video(video_id, **kwargs)
    
    def search_videos(
        self,
        query: str,
        max_results: int = 20,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search for videos"""
        return self.search.search_videos(query, max_results, **kwargs)
    
    def get_channel(self, channel_id: str, **kwargs) -> Dict[str, Any]:
        """Get channel details"""
        if self.channel:
            return self.channel.get_channel(channel_id, **kwargs)
        else:
            return {"error": "Channel endpoint not available"}
    
    def get_comments(
        self,
        video_id: str,
        max_comments: int = 100,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Get video comments"""
        return self.comments.get_comments(video_id, max_comments, **kwargs)
    
    def get_playlist(self, playlist_id: str, **kwargs) -> Dict[str, Any]:
        """Get playlist details"""
        if self.playlist:
            return self.playlist.get_playlist(playlist_id, **kwargs)
        else:
            return {"error": "Playlist endpoint not available"}
    
    def batch_get_videos(self, video_ids: List[str]) -> Dict[str, Any]:
        """Get multiple videos at once (parallel)"""
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(self.get_video, vid): vid
                for vid in video_ids
            }
            
            results = {}
            for future in concurrent.futures.as_completed(futures):
                video_id = futures[future]
                try:
                    results[video_id] = future.result()
                except Exception as e:
                    results[video_id] = {"error": str(e)}
            
            return results
    
    def clear_cache(self, pattern: str = "*"):
        """Clear cache"""
        self.request_manager.cache.clear(pattern)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get client statistics"""
        return {
            **self.stats,
            "endpoints_available": {
                "video": True,
                "search": True,
                "comments": True,
                "channel": CHANNEL_AVAILABLE,
                "playlist": PLAYLIST_AVAILABLE
            }
        }