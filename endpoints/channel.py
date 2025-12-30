"""
Enhanced channel endpoint operations
"""
from typing import Dict, Any, List, Optional
import re

class ChannelEndpoint:
    """Handle channel operations with video fetching"""
    
    def __init__(self, request_manager):
        self.request_manager = request_manager
    
    def get_channel(
        self,
        channel_id: str,
        include_videos: bool = False,
        max_videos: int = 20,
        client_name: str = "WEB",
        **kwargs
    ) -> Dict[str, Any]:
        """Get channel details with optional videos"""
        response = self.request_manager.make_request(
            endpoint="browse",
            data={"browseId": channel_id},
            client_name=client_name,
            **kwargs
        )
        
        # Parse channel response
        metadata = response.get("metadata", {}).get("channelMetadataRenderer", {})
        
        channel_data = {
            "id": channel_id,
            "title": metadata.get("title", ""),
            "description": metadata.get("description", ""),
            "vanity_channel_url": metadata.get("vanityChannelUrl", ""),
            "rss_url": metadata.get("rssUrl", ""),
            "is_family_safe": metadata.get("isFamilySafe", True),
            "keywords": metadata.get("keywords", ""),
            "avatar_url": self._get_avatar_url(response),
            "banner_url": self._get_banner_url(response),
            "subscriber_count": self._get_subscriber_count(response),
            "view_count": self._get_view_count(response),
            "video_count": self._get_video_count(response),
            "is_verified": self._is_verified(response)
        }
        
        if include_videos:
            channel_data["videos"] = self.get_channel_videos(channel_id, max_videos)
        
        return channel_data
    
    def get_channel_videos(
        self,
        channel_id: str,
        max_videos: int = 20,
        sort_by: str = "newest",
        client_name: str = "WEB",
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Get channel videos"""
        # Use browse endpoint with channel videos tab
        response = self.request_manager.make_request(
            endpoint="browse",
            data={
                "browseId": channel_id,
                "params": self._get_videos_params(sort_by)
            },
            client_name=client_name,
            **kwargs
        )
        
        return self._parse_channel_videos(response, max_videos)
    
    def _get_videos_params(self, sort_by: str) -> str:
        """Get parameters for sorting channel videos"""
        params_map = {
            "newest": "EgZ2aWRlb3PyBgQKAjoA",
            "popular": "EgZ2aWRlb3PyBgUKA5oBAA%3D%3D",
            "oldest": "EgZ2aWRlb3PyBgQKAjoB"
        }
        return params_map.get(sort_by, "EgZ2aWRlb3PyBgQKAjoA")
    
    def _parse_channel_videos(self, response: Dict[str, Any], max_videos: int) -> List[Dict[str, Any]]:
        """Parse videos from channel response"""
        videos = []
        
        try:
            # Navigate through the response structure
            tabs = response.get("contents", {}).get("twoColumnBrowseResultsRenderer", {}).get("tabs", [])
            
            for tab in tabs:
                tab_renderer = tab.get("tabRenderer", {})
                if tab_renderer.get("title", "").lower() in ["videos", "home"]:
                    contents = tab_renderer.get("content", {}).get("sectionListRenderer", {}).get("contents", [])
                    
                    for section in contents:
                        item_section = section.get("itemSectionRenderer", {})
                        if item_section:
                            items = item_section.get("contents", [])
                            for item in items:
                                if "gridVideoRenderer" in item:
                                    video = item["gridVideoRenderer"]
                                    videos.append(self._parse_grid_video(video))
                                elif "videoRenderer" in item:
                                    video = item["videoRenderer"]
                                    videos.append(self._parse_video_renderer(video))
        
        except Exception as e:
            print(f"Error parsing channel videos: {e}")
        
        return videos[:max_videos]
    
    def _parse_grid_video(self, video: Dict[str, Any]) -> Dict[str, Any]:
        """Parse video from grid renderer"""
        return {
            "id": video.get("videoId"),
            "title": video.get("title", {}).get("runs", [{}])[0].get("text", ""),
            "thumbnail": video.get("thumbnail", {}).get("thumbnails", [{}])[-1].get("url", ""),
            "view_count": video.get("viewCountText", {}).get("simpleText", ""),
            "duration": video.get("lengthText", {}).get("simpleText", ""),
            "published_time": video.get("publishedTimeText", {}).get("simpleText", "")
        }
    
    def _parse_video_renderer(self, video: Dict[str, Any]) -> Dict[str, Any]:
        """Parse video from video renderer"""
        return {
            "id": video.get("videoId"),
            "title": "".join([run.get("text", "") for run in video.get("title", {}).get("runs", [])]),
            "thumbnail": video.get("thumbnail", {}).get("thumbnails", [{}])[-1].get("url", ""),
            "view_count": video.get("viewCountText", {}).get("simpleText", ""),
            "duration": video.get("lengthText", {}).get("simpleText", ""),
            "published_time": video.get("publishedTimeText", {}).get("simpleText", "")
        }
    
    def _get_avatar_url(self, response: Dict[str, Any]) -> str:
        """Extract channel avatar URL"""
        avatar = response.get("header", {}).get("c4TabbedHeaderRenderer", {}).get("avatar", {})
        thumbnails = avatar.get("thumbnails", [{}])
        return thumbnails[-1].get("url", "") if thumbnails else ""
    
    def _get_banner_url(self, response: Dict[str, Any]) -> str:
        """Extract channel banner URL"""
        banner = response.get("header", {}).get("c4TabbedHeaderRenderer", {}).get("banner", {})
        thumbnails = banner.get("thumbnails", [{}])
        return thumbnails[-1].get("url", "") if thumbnails else ""
    
    def _get_subscriber_count(self, response: Dict[str, Any]) -> str:
        """Extract subscriber count"""
        header = response.get("header", {}).get("c4TabbedHeaderRenderer", {})
        subscriber_text = header.get("subscriberCountText", {}).get("simpleText", "")
        return subscriber_text
    
    def _get_view_count(self, response: Dict[str, Any]) -> str:
        """Extract total view count"""
        metadata = response.get("metadata", {}).get("channelMetadataRenderer", {})
        # This might be in different locations
        return metadata.get("viewCount", "")
    
    def _get_video_count(self, response: Dict[str, Any]) -> int:
        """Extract video count"""
        try:
            # Look for video count in header
            header = response.get("header", {}).get("c4TabbedHeaderRenderer", {})
            stats = header.get("headerLinks", {}).get("channelHeaderLinksRenderer", {}).get("primaryLinks", [])
            
            for stat in stats:
                title = stat.get("title", {}).get("simpleText", "")
                if "videos" in title.lower():
                    count_text = stat.get("secondaryText", {}).get("simpleText", "")
                    # Extract number
                    import re
                    match = re.search(r'[\d,]+', count_text)
                    if match:
                        return int(match.group().replace(',', ''))
        
        except Exception:
            pass
        
        return 0
    
    def _is_verified(self, response: Dict[str, Any]) -> bool:
        """Check if channel is verified"""
        header = response.get("header", {}).get("c4TabbedHeaderRenderer", {})
        badges = header.get("badges", [])
        
        for badge in badges:
            badge_type = badge.get("metadataBadgeRenderer", {}).get("style", "")
            if badge_type == "BADGE_STYLE_TYPE_VERIFIED":
                return True
        
        return False