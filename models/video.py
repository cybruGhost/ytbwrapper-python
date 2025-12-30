"""
Comprehensive Video data model for YouTube video metadata and streaming data
"""
from dataclasses import dataclass, asdict, field
from typing import List, Optional, Dict, Any
from datetime import datetime

@dataclass
class Video:
    # Basic video identification
    id: str
    title: str
    description: str
    channel_id: str
    author: str
    view_count: int
    length_seconds: int
    
    # Optional fields with defaults
    keywords: List[str] = field(default_factory=list)
    thumbnail_url: str = ""
    
    # Video status flags
    allow_ratings: bool = True
    average_rating: float = 0.0
    is_live: bool = False
    is_upcoming: bool = False
    is_private: bool = False
    is_unlisted: bool = False
    is_unplugged_corpus: bool = False
    is_crawlable: bool = True
    is_owner_viewing: bool = False
    is_family_safe: bool = True
    
    # Format and streaming data
    has_legacy_formats: bool = False
    formats: List[Dict[str, Any]] = field(default_factory=list)
    adaptive_formats: List[Dict[str, Any]] = field(default_factory=list)
    
    # Separate audio/video streams
    audio_streams: List[Dict[str, Any]] = field(default_factory=list)
    video_streams: List[Dict[str, Any]] = field(default_factory=list)
    
    # Additional metadata
    expires_in_seconds: Optional[int] = None
    dash_manifest_url: Optional[str] = None
    hls_manifest_url: Optional[str] = None
    publish_date: Optional[str] = None
    upload_date: Optional[str] = None
    category: Optional[str] = None
    available_countries: List[str] = field(default_factory=list)
    
    # Video features
    has_captions: bool = False
    has_storyboards: bool = False
    has_cards: bool = False
    has_endscreen: bool = False
    
    # Live streaming details
    live_broadcast_details: Dict[str, Any] = field(default_factory=dict)
    
    # New fields from API response
    comments_preview: List[Dict[str, Any]] = field(default_factory=list)
    transcript: Optional[Dict[str, Any]] = None
    streams: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        """Initialize default values for all optional fields"""
        # Initialize all list fields to empty lists if None
        list_fields = [
            'keywords', 'formats', 'adaptive_formats', 
            'audio_streams', 'video_streams', 'available_countries',
            'comments_preview'
        ]
        
        for field_name in list_fields:
            if getattr(self, field_name) is None:
                setattr(self, field_name, [])
        
        # Initialize dict fields to empty dicts if None
        dict_fields = ['live_broadcast_details']
        for field_name in dict_fields:
            if getattr(self, field_name) is None:
                setattr(self, field_name, {})
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary for API response (excludes large/complex fields)
        Suitable for basic video information
        """
        data = asdict(self)
        
        # Fields to exclude from basic response
        exclude_fields = {
            'formats',
            'adaptive_formats', 
            'audio_streams',
            'video_streams',
            'live_broadcast_details',
            'comments_preview',
            'transcript',
            'streams'
        }
        
        for field_name in exclude_fields:
            data.pop(field_name, None)
        
        return data
    
    def to_full_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary with ALL fields including streaming data
        Suitable for detailed video information
        """
        return asdict(self)
    
    @property
    def duration_minutes(self) -> float:
        """Get duration in minutes (rounded to 2 decimal places)"""
        return round(self.length_seconds / 60, 2)
    
    @property
    def duration_formatted(self) -> str:
        """Get formatted duration as HH:MM:SS or MM:SS"""
        hours = self.length_seconds // 3600
        minutes = (self.length_seconds % 3600) // 60
        seconds = self.length_seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        return f"{minutes}:{seconds:02d}"
    
    @property
    def is_short(self) -> bool:
        """Check if video is short (less than 4 minutes)"""
        return self.length_seconds < 240
    
    @property
    def is_music(self) -> bool:
        """Check if video is likely music content"""
        music_keywords = {'music', 'song', 'audio', 'album', 'track', 'mv', 
                         'official video', 'lyric', 'cover'}
        music_categories = {'Music', 'Entertainment'}
        
        # Check category
        if self.category and self.category in music_categories:
            return True
        
        # Check keywords
        if self.keywords:
            lower_keywords = [k.lower() for k in self.keywords]
            if any(mk in ' '.join(lower_keywords) for mk in music_keywords):
                return True
        
        # Check description
        desc_lower = self.description.lower()
        music_indicators = [
            'official music video', 'music video', 'stream on',
            'spotify', 'apple music', 'music by', 'produced by',
            'written by', 'composer'
        ]
        
        return any(indicator in desc_lower for indicator in music_indicators)
    
    @property
    def has_audio(self) -> bool:
        """Check if video has audio streams available"""
        return len(self.audio_streams) > 0
    
    @property
    def best_audio_stream(self) -> Optional[Dict[str, Any]]:
        """Get the best audio stream (highest bitrate)"""
        if not self.audio_streams:
            return None
        
        return max(
            self.audio_streams,
            key=lambda x: int(x.get('bitrate', 0)),
            default=None
        )
    
    @property
    def best_video_stream(self) -> Optional[Dict[str, Any]]:
        """Get the best video stream (highest resolution)"""
        if not self.video_streams:
            return None
        
        def resolution_value(stream: Dict[str, Any]) -> int:
            """Extract resolution as integer for comparison"""
            res = stream.get('resolution', '0x0')
            if 'x' in res:
                return int(res.split('x')[1])  # Use height as measure
            return 0
        
        return max(
            self.video_streams,
            key=resolution_value,
            default=None
        )
    
    def get_thumbnail(self, quality: str = "maxres") -> str:
        """
        Get thumbnail URL for specific quality
        Available qualities: maxres, sd, hq, mq, default
        """
        # Return existing URL if it matches requested quality
        if quality in self.thumbnail_url.lower():
            return self.thumbnail_url
        
        # Construct URL based on video ID
        if self.id:
            return f"https://i.ytimg.com/vi/{self.id}/{quality}default.jpg"
        
        return self.thumbnail_url
    
    def get_all_thumbnails(self) -> Dict[str, str]:
        """Get all available thumbnail URLs in different qualities"""
        if not self.id:
            return {}
        
        qualities = ["maxres", "sd", "hq", "mq", "default"]
        return {
            quality: f"https://i.ytimg.com/vi/{self.id}/{quality}default.jpg"
            for quality in qualities
        }
    
    def get_stream_summary(self) -> Dict[str, Any]:
        """Get comprehensive streaming information summary"""
        best_audio = self.best_audio_stream
        best_video = self.best_video_stream
        
        return {
            "has_audio": self.has_audio,
            "audio_streams": len(self.audio_streams),
            "video_streams": len(self.video_streams),
            "formats": len(self.formats),
            "adaptive_formats": len(self.adaptive_formats),
            "best_audio_bitrate": best_audio.get('bitrate') if best_audio else None,
            "best_video_resolution": best_video.get('resolution') if best_video else None,
            "has_dash": bool(self.dash_manifest_url),
            "has_hls": bool(self.hls_manifest_url),
            "expires_in_seconds": self.expires_in_seconds,
            "is_live": self.is_live
        }
    
    @property
    def metadata_summary(self) -> Dict[str, Any]:
        """Get a summary of video metadata"""
        return {
            "id": self.id,
            "title": self.title[:100] + "..." if len(self.title) > 100 else self.title,
            "author": self.author,
            "duration": self.duration_formatted,
            "views": self.view_count,
            "is_music": self.is_music,
            "is_short": self.is_short,
            "is_live": self.is_live,
            "category": self.category,
            "upload_date": self.upload_date,
            "has_captions": self.has_captions,
            "is_family_safe": self.is_family_safe
        }
    
    def validate(self) -> List[str]:
        """
        Validate video data and return list of warnings/issues
        Returns empty list if video data is valid
        """
        warnings = []
        
        # Required field checks
        if not self.id:
            warnings.append("Missing video ID")
        
        if not self.title:
            warnings.append("Missing video title")
        
        if self.length_seconds <= 0:
            warnings.append("Invalid video duration")
        
        # Data consistency checks
        if self.is_live and self.length_seconds > 0:
            warnings.append("Live video has non-zero duration")
        
        if self.is_private and self.view_count > 0:
            warnings.append("Private video has view count")
        
        # Format availability checks
        if not self.has_audio and len(self.video_streams) > 0:
            warnings.append("Video has video streams but no audio streams")
        
        return warnings