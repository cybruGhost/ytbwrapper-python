"""
Enhanced search endpoint operations
"""
from typing import Dict, Any, List, Optional
from utils.parsers import parse_search_response, parse_video_response

class SearchEndpoint:
    """Handle search operations with music focus"""
    
    def __init__(self, request_manager):
        self.request_manager = request_manager
    
    def search_videos(
        self,
        query: str,
        max_results: int = 20,
        search_type: str = "video",  # video, channel, playlist, movie
        duration: Optional[str] = None,  # short, medium, long
        sort_by: str = "relevance",  # relevance, rating, upload_date, view_count
        client_name: str = "WEB",
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search for videos with filters"""
        
        # Build search params based on filters
        params = self._build_search_params(search_type, duration, sort_by)
        
        response = self.request_manager.make_request(
            endpoint="search",
            data={
                "query": query,
                "params": params
            },
            client_name=client_name,
            **kwargs
        )
        
        videos = parse_search_response(response)
        return videos[:max_results]
    
    def search_music(
        self,
        query: str,
        max_results: int = 20,
        client_name: str = "WEB",
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Specialized search for music videos"""
        # Search with music-specific filters
        return self.search_videos(
            query=query,
            max_results=max_results,
            search_type="video",
            duration="medium",  # Typical song length
            client_name=client_name,
            **kwargs
        )
    
    def search_audio_only(
        self,
        query: str,
        max_results: int = 20,
        client_name: str = "WEB",
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search for audio content (music, podcasts, etc.)"""
        # Add "audio" to query for better results
        enhanced_query = f"{query} audio"
        
        response = self.request_manager.make_request(
            endpoint="search",
            data={
                "query": enhanced_query,
                "params": "EgIQAQ%3D%3D"  # Video search
            },
            client_name=client_name,
            **kwargs
        )
        
        videos = parse_search_response(response)
        
        # Enhance results with audio stream info
        for video in videos:
            video_id = video.get("id")
            if video_id:
                # Get audio stream availability
                try:
                    from endpoints.video import VideoEndpoint
                    video_endpoint = VideoEndpoint(self.request_manager)
                    audio_stream = video_endpoint.get_best_audio_stream(video_id)
                    video["has_audio_stream"] = bool(audio_stream)
                    if audio_stream:
                        video["audio_bitrate"] = audio_stream.get("bitrate")
                except:
                    video["has_audio_stream"] = False
        
        return videos[:max_results]
    
    def _build_search_params(self, search_type: str, duration: Optional[str], sort_by: str) -> str:
        """Build YouTube search parameters string"""
        # Base parameter for videos
        params = "EgIQAQ%3D%3D"  # Videos only
        
        # Modify based on search type
        if search_type == "channel":
            params = "EgIQAg%3D%3D"
        elif search_type == "playlist":
            params = "EgIQAw%3D%3D"
        elif search_type == "movie":
            params = "EgIQBA%3D%3D"
        
        # Add duration filter
        if duration == "short":
            params = "EgQQARgB"
        elif duration == "medium":
            params = "EgQQARgC"
        elif duration == "long":
            params = "EgQQARgD"
        
        # Add sort filter (needs to be combined properly)
        # This is simplified - actual YouTube params are more complex
        if sort_by == "upload_date":
            params = "EgQIAhAB"
        elif sort_by == "view_count":
            params = "EgQIAxAB"
        elif sort_by == "rating":
            params = "EgQIAhAB"
        
        return params