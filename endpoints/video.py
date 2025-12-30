"""
Video endpoint operations with audio streaming support
"""
from typing import Dict, Any, Optional, List
from models.video import Video
from utils.parsers import parse_video_response, parse_streaming_formats, extract_audio_streams, find_best_audio_stream

class VideoEndpoint:
    """Handle all video-related operations with audio streaming"""
    
    def __init__(self, request_manager):
        self.request_manager = request_manager
    
    def get_video(
        self,
        video_id: str,
        include_comments: bool = False,
        include_transcript: bool = False,
        include_streams: bool = False,
        include_all_details: bool = False,
        client_name: str = "WEB",
        **kwargs
    ) -> Dict[str, Any]:
        """Get video details with optional extras"""
        response = self.request_manager.make_request(
            endpoint="player",
            data={
                "videoId": video_id,
                "contentCheckOk": True,
                "racyCheckOk": True
            },
            client_name=client_name,
            **kwargs
        )
        
        # Parse the response
        video_data = parse_video_response(response)
        
        # Get streaming data if requested
        if include_streams:
            streaming_data = response.get("streamingData", {})
            video_data["streams"] = parse_streaming_formats(streaming_data)
        
        # Additional data if requested
        extra_data = {}
        
        if include_comments:
            extra_data["comments_preview"] = self._get_comments_preview(video_id)
        
        if include_transcript:
            extra_data["transcript"] = self._get_transcript(video_id)
        
        # Create Video object with required fields
        video_obj = Video(
            id=video_data.get("id", ""),
            title=video_data.get("title", ""),
            description=video_data.get("description", ""),
            channel_id=video_data.get("channel_id", ""),
            author=video_data.get("author", ""),
            view_count=video_data.get("view_count", 0),
            length_seconds=video_data.get("length_seconds", 0),
            keywords=video_data.get("keywords", []),
            thumbnail_url=video_data.get("thumbnail_url", ""),
            allow_ratings=video_data.get("allow_ratings", True),
            average_rating=video_data.get("average_rating", 0.0),
            is_live=video_data.get("is_live", False),
            is_upcoming=video_data.get("is_upcoming", False),
            is_private=video_data.get("is_private", False),
            is_unlisted=video_data.get("is_unlisted", False),
            is_unplugged_corpus=video_data.get("is_unplugged_corpus", False),
            is_crawlable=video_data.get("is_crawlable", True),
            is_owner_viewing=video_data.get("is_owner_viewing", False),
            is_family_safe=video_data.get("is_family_safe", True),
            has_legacy_formats=video_data.get("has_legacy_formats", False),
            formats=video_data.get("formats", []),
            adaptive_formats=video_data.get("adaptive_formats", []),
            audio_streams=video_data.get("audio_streams", []),
            video_streams=video_data.get("video_streams", []),
            expires_in_seconds=video_data.get("expires_in_seconds"),
            dash_manifest_url=video_data.get("dash_manifest_url"),
            hls_manifest_url=video_data.get("hls_manifest_url"),
            publish_date=video_data.get("publish_date"),
            upload_date=video_data.get("upload_date"),
            category=video_data.get("category"),
            available_countries=video_data.get("available_countries", []),
            has_captions=video_data.get("has_captions", False),
            has_storyboards=False,
            has_cards=False,
            has_endscreen=False,
            live_broadcast_details=video_data.get("live_broadcast_details", {}),
            comments_preview=extra_data.get("comments_preview", []),
            transcript=extra_data.get("transcript"),
            streams=video_data.get("streams")
        )
        
        # Return full details if requested
        if include_all_details:
            result = video_obj.to_full_dict()
            if include_streams:
                result["streaming_info"] = self.get_video_streams(video_id)
            return result
        
        # Return basic info
        result = video_obj.to_dict()
        
        # Add extra fields if requested
        if include_comments and extra_data.get("comments_preview"):
            result["comments_preview"] = extra_data["comments_preview"]
        
        if include_transcript and extra_data.get("transcript"):
            result["transcript"] = extra_data["transcript"]
        
        if include_streams and video_data.get("streams"):
            result["streams"] = video_data["streams"]
        
        return result
    
    def _extract_audio_streams(self, streaming_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract audio-only streams from streaming data"""
        return extract_audio_streams(streaming_data)
    
    def get_video_streams(self, video_id: str) -> Dict[str, Any]:
        """Get all available video and audio streams"""
        response = self.request_manager.make_request(
            endpoint="player",
            data={
                "videoId": video_id,
                "contentCheckOk": True,
                "racyCheckOk": True,
                "params": "CgIQBg=="
            }
        )
        
        # Parse streaming data
        streaming_data = response.get("streamingData", {})
        
        return {
            "formats": streaming_data.get("formats", []),
            "adaptive_formats": streaming_data.get("adaptiveFormats", []),
            "audio_only": self._extract_audio_streams(streaming_data),
            "expires_in_seconds": streaming_data.get("expiresInSeconds"),
            "dash_manifest_url": streaming_data.get("dashManifestUrl")
        }
    
    def get_best_audio_stream(self, video_id: str) -> Optional[Dict[str, Any]]:
        """Get the best quality audio stream for music"""
        streams_data = self.get_video_streams(video_id)
        audio_streams = streams_data.get("audio_only", [])
        
        if not audio_streams:
            return None
        
        return find_best_audio_stream(audio_streams)
    
    def get_audio_direct_url(self, video_id: str) -> Optional[str]:
        """Get direct audio URL if available (for streaming)"""
        best_audio = self.get_best_audio_stream(video_id)
        
        if not best_audio:
            return None
        
        # Return the URL if available
        return best_audio.get("url")
    
    def _get_comments_preview(self, video_id: str, limit: int = 5) -> list:
        """Get preview of comments"""
        try:
            from endpoints.comments import CommentsEndpoint
            comments_endpoint = CommentsEndpoint(self.request_manager)
            comments_data = comments_endpoint.get_comments(video_id, max_comments=limit)
            return comments_data.get("comments", [])
        except Exception as e:
            print(f"Error getting comments preview: {e}")
            return []
    
    def _get_transcript(self, video_id: str) -> Optional[dict]:
        """Get video transcript"""
        try:
            response = self.request_manager.make_request(
                endpoint="get_transcript",
                data={"videoId": video_id}
            )
            return response
        except Exception as e:
            print(f"Error getting transcript: {e}")
            return None
    
    def get_related_videos(self, video_id: str, limit: int = 20) -> list:
        """Get related videos"""
        response = self.request_manager.make_request(
            endpoint="next",
            data={"videoId": video_id}
        )
        
        # Parse related videos from response
        contents = response.get("contents", {})
        related_videos = []
        
        # Implementation depends on YouTube's response structure
        # This is a simplified version
        return related_videos
