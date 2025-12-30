"""
Playlist endpoint operations
"""
from typing import Dict, Any, List

class PlaylistEndpoint:
    """Handle playlist operations"""
    
    def __init__(self, request_manager):
        self.request_manager = request_manager
    
    def get_playlist(
        self,
        playlist_id: str,
        max_videos: int = 50,
        client_name: str = "WEB",
        **kwargs
    ) -> Dict[str, Any]:
        """Get playlist details"""
        response = self.request_manager.make_request(
            endpoint="browse",
            data={"browseId": f"VL{playlist_id}"},
            client_name=client_name,
            **kwargs
        )
        
        # Parse playlist response
        metadata = response.get("metadata", {}).get("playlistMetadataRenderer", {})
        
        playlist_data = {
            "id": playlist_id,
            "title": metadata.get("title", ""),
            "description": "",
            "video_count": self._get_video_count(response),
            "view_count": self._get_view_count(response),
            "last_updated": "",
            "videos": self._get_playlist_videos(response, max_videos)
        }
        
        return playlist_data
    
    def _get_video_count(self, response: Dict[str, Any]) -> int:
        """Get number of videos in playlist"""
        try:
            stats = response.get("sidebar", {}).get("playlistSidebarRenderer", {}).get("items", [{}])[0]
            count_text = stats.get("playlistSidebarPrimaryInfoRenderer", {}).get("stats", [{}])[0].get("runs", [{}])[0].get("text", "0")
            return int(''.join(filter(str.isdigit, count_text)) or 0)
        except:
            return 0
    
    def _get_view_count(self, response: Dict[str, Any]) -> str:
        """Get playlist view count"""
        try:
            stats = response.get("sidebar", {}).get("playlistSidebarRenderer", {}).get("items", [{}])[0]
            views = stats.get("playlistSidebarPrimaryInfoRenderer", {}).get("stats", [{}])[1].get("simpleText", "")
            return views
        except:
            return "0"
    
    def _get_playlist_videos(self, response: Dict[str, Any], max_videos: int) -> List[Dict[str, Any]]:
        """Extract videos from playlist"""
        videos = []
        
        try:
            contents = response.get("contents", {}).get("twoColumnBrowseResultsRenderer", {}).get("tabs", [{}])[0]
            playlist = contents.get("tabRenderer", {}).get("content", {}).get("sectionListRenderer", {}).get("contents", [{}])[0]
            items = playlist.get("itemSectionRenderer", {}).get("contents", [{}])[0].get("playlistVideoListRenderer", {}).get("contents", [])
            
            for item in items[:max_videos]:
                video = item.get("playlistVideoRenderer", {})
                if video:
                    videos.append({
                        "id": video.get("videoId"),
                        "title": video.get("title", {}).get("runs", [{}])[0].get("text", ""),
                        "duration": video.get("lengthText", {}).get("simpleText", ""),
                        "thumbnail": video.get("thumbnail", {}).get("thumbnails", [{}])[0].get("url", "")
                    })
        except Exception as e:
            print(f"Error parsing playlist videos: {e}")
        
        return videos