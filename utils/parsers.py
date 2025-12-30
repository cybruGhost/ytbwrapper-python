"""
Enhanced response parsers for YouTube API with streaming support
"""
import re
from typing import Dict, Any, List, Optional

def parse_video_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """Parse video player response with enhanced metadata"""
    video_details = response.get("videoDetails", {})
    streaming_data = response.get("streamingData", {})
    
    # Get microformat for more info
    microformat = response.get("microformat", {}).get("playerMicroformatRenderer", {})
    
    # Parse publish date
    publish_date = microformat.get("publishDate", "")
    upload_date = microformat.get("uploadDate", "")
    
    # Parse category
    category = microformat.get("category", "")
    
    # Parse available countries
    available_countries = microformat.get("availableCountries", [])
    
    # Get live streaming info if available
    is_live = video_details.get("isLive", False)
    is_live_content = video_details.get("isLiveContent", False)
    is_upcoming = video_details.get("isUpcoming", False)
    
    # Get live broadcast details
    live_broadcast_details = response.get("liveBroadcastDetails", {})
    
    # Extract captions info
    captions = response.get("captions", {})
    has_captions = bool(captions.get("playerCaptionsTracklistRenderer", {}))
    
    return {
        "id": video_details.get("videoId"),
        "title": video_details.get("title"),
        "description": video_details.get("shortDescription", ""),
        "channel_id": video_details.get("channelId"),
        "author": video_details.get("author"),
        "view_count": int(video_details.get("viewCount", 0)),
        "length_seconds": int(video_details.get("lengthSeconds", 0)),
        "keywords": video_details.get("keywords", []),
        "thumbnail_url": f"https://i.ytimg.com/vi/{video_details.get('videoId')}/maxresdefault.jpg",
        "allow_ratings": video_details.get("allowRatings", True),
        "average_rating": float(video_details.get("averageRating", 0)),
        "is_live": is_live or is_live_content,
        "is_upcoming": is_upcoming,
        "is_private": video_details.get("isPrivate", False),
        "is_unlisted": video_details.get("isUnlisted", False),
        "is_unplugged_corpus": video_details.get("isUnpluggedCorpus", False),
        "is_crawlable": video_details.get("isCrawlable", True),
        "is_owner_viewing": video_details.get("isOwnerViewing", False),
        "is_family_safe": video_details.get("isFamilySafe", True),
        "has_legacy_formats": streaming_data.get("hasLegacyFormats", False),
        "formats": streaming_data.get("formats", []),
        "adaptive_formats": streaming_data.get("adaptiveFormats", []),
        "expires_in_seconds": streaming_data.get("expiresInSeconds"),
        "dash_manifest_url": streaming_data.get("dashManifestUrl"),
        "hls_manifest_url": streaming_data.get("hlsManifestUrl"),
        "publish_date": publish_date,
        "upload_date": upload_date,
        "category": category,
        "available_countries": available_countries,
        "live_broadcast_details": live_broadcast_details,
        "has_captions": has_captions,
        "has_storyboards": False,  # Simplified
        "has_cards": False,  # Simplified
        "has_endscreen": False,  # Simplified
        "audio_streams": extract_audio_streams(streaming_data),
        "video_streams": extract_video_streams(streaming_data)
    }

def parse_streaming_formats(streaming_data: Dict[str, Any]) -> Dict[str, Any]:
    """Parse and organize streaming formats for easy access"""
    formats = streaming_data.get("formats", [])
    adaptive_formats = streaming_data.get("adaptiveFormats", [])
    
    # Extract audio and video streams separately
    audio_streams = extract_audio_streams(streaming_data)
    video_streams = extract_video_streams(streaming_data)
    
    # Find best quality streams
    best_audio = find_best_audio_stream(audio_streams)
    best_video = find_best_video_stream(video_streams)
    
    return {
        "formats": formats,
        "adaptive_formats": adaptive_formats,
        "audio_streams": audio_streams,
        "video_streams": video_streams,
        "combined_formats": extract_combined_formats(formats),
        "best_audio": best_audio,
        "best_video": best_video,
        "has_dash": bool(streaming_data.get("dashManifestUrl")),
        "has_hls": bool(streaming_data.get("hlsManifestUrl")),
        "expires_in_seconds": streaming_data.get("expiresInSeconds"),
        "dash_manifest_url": streaming_data.get("dashManifestUrl"),
        "hls_manifest_url": streaming_data.get("hlsManifestUrl")
    }

def extract_audio_streams(streaming_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract audio-only streams from streaming data"""
    audio_streams = []
    adaptive_formats = streaming_data.get("adaptiveFormats", [])
    
    for fmt in adaptive_formats:
        mime_type = fmt.get("mimeType", "").lower()
        
        # Check if it's an audio stream
        if "audio" in mime_type and "video" not in mime_type:
            audio_stream = {
                "itag": fmt.get("itag"),
                "mime_type": fmt.get("mimeType", ""),
                "bitrate": fmt.get("bitrate"),
                "approx_duration_ms": fmt.get("approxDurationMs"),
                "audio_sample_rate": fmt.get("audioSampleRate"),
                "audio_channels": fmt.get("audioChannels"),
                "loudness_db": fmt.get("loudnessDb"),
                "content_length": fmt.get("contentLength"),
                "audio_quality": fmt.get("audioQuality", "AUDIO_QUALITY_MEDIUM")
            }
            
            # Add URL or cipher info
            if "url" in fmt:
                audio_stream["url"] = fmt["url"]
                audio_stream["has_direct_url"] = True
                audio_stream["requires_signature"] = False
            elif "signatureCipher" in fmt:
                audio_stream["signature_cipher"] = fmt["signatureCipher"]
                audio_stream["has_direct_url"] = False
                audio_stream["requires_signature"] = True
            elif "cipher" in fmt:
                audio_stream["cipher"] = fmt["cipher"]
                audio_stream["has_direct_url"] = False
                audio_stream["requires_signature"] = True
            
            # Parse codec info
            codec_match = re.search(r'codecs="([^"]+)"', mime_type)
            if codec_match:
                audio_stream["codec"] = codec_match.group(1)
            
            audio_streams.append(audio_stream)
    
    # Sort by bitrate (higher is better)
    audio_streams.sort(key=lambda x: int(x.get("bitrate", 0)), reverse=True)
    
    return audio_streams

def extract_video_streams(streaming_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract video-only streams from streaming data"""
    video_streams = []
    adaptive_formats = streaming_data.get("adaptiveFormats", [])
    
    for fmt in adaptive_formats:
        mime_type = fmt.get("mimeType", "").lower()
        
        # Check if it's a video stream
        if "video" in mime_type:
            video_stream = {
                "itag": fmt.get("itag"),
                "mime_type": fmt.get("mimeType", ""),
                "bitrate": fmt.get("bitrate"),
                "width": fmt.get("width"),
                "height": fmt.get("height"),
                "fps": fmt.get("fps"),
                "approx_duration_ms": fmt.get("approxDurationMs"),
                "content_length": fmt.get("contentLength"),
                "quality_label": fmt.get("qualityLabel", "")
            }
            
            # Add URL or cipher info
            if "url" in fmt:
                video_stream["url"] = fmt["url"]
                video_stream["has_direct_url"] = True
            elif "signatureCipher" in fmt:
                video_stream["signature_cipher"] = fmt["signatureCipher"]
                video_stream["has_direct_url"] = False
            elif "cipher" in fmt:
                video_stream["cipher"] = fmt["cipher"]
                video_stream["has_direct_url"] = False
            
            video_streams.append(video_stream)
    
    return video_streams

def extract_combined_formats(formats: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Extract combined video+audio formats"""
    combined = []
    
    for fmt in formats:
        mime_type = fmt.get("mimeType", "").lower()
        
        # Combined formats usually have both audio and video
        if "audio" in mime_type and "video" in mime_type:
            combined_format = {
                "itag": fmt.get("itag"),
                "mime_type": fmt.get("mimeType", ""),
                "bitrate": fmt.get("bitrate"),
                "width": fmt.get("width"),
                "height": fmt.get("height"),
                "fps": fmt.get("fps"),
                "approx_duration_ms": fmt.get("approxDurationMs"),
                "content_length": fmt.get("contentLength"),
                "quality_label": fmt.get("qualityLabel", "")
            }
            
            if "url" in fmt:
                combined_format["url"] = fmt["url"]
                combined_format["has_direct_url"] = True
            elif "signatureCipher" in fmt:
                combined_format["signature_cipher"] = fmt["signatureCipher"]
                combined_format["has_direct_url"] = False
            elif "cipher" in fmt:
                combined_format["cipher"] = fmt["cipher"]
                combined_format["has_direct_url"] = False
            
            combined.append(combined_format)
    
    return combined

def find_best_audio_stream(audio_streams: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Find the best quality audio stream"""
    if not audio_streams:
        return None
    
    # Sort by bitrate and prefer streams with direct URLs
    sorted_streams = sorted(
        audio_streams,
        key=lambda x: (
            -int(x.get("bitrate", 0)),  # Higher bitrate first
            x.get("has_direct_url", False)  # Direct URLs preferred
        )
    )
    
    return sorted_streams[0] if sorted_streams else None

def find_best_video_stream(video_streams: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Find the best quality video stream"""
    if not video_streams:
        return None
    
    # Sort by resolution and prefer streams with direct URLs
    sorted_streams = sorted(
        video_streams,
        key=lambda x: (
            -x.get("height", 0),  # Higher resolution first
            -x.get("width", 0),
            x.get("has_direct_url", False)  # Direct URLs preferred
        )
    )
    
    return sorted_streams[0] if sorted_streams else None

def parse_search_response(response: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse search response with detailed video info"""
    contents = response.get("contents", {})
    videos = []
    
    try:
        # Try to find search results in various structures
        sections = contents.get("twoColumnSearchResultsRenderer", {}).get("primaryContents", {}).get("sectionListRenderer", {}).get("contents", [])
        
        for section in sections:
            item_section = section.get("itemSectionRenderer", {})
            if not item_section:
                continue
                
            items = item_section.get("contents", [])
            for item in items:
                if "videoRenderer" in item:
                    video = item["videoRenderer"]
                    videos.append({
                        "id": video.get("videoId"),
                        "title": "".join([run.get("text", "") for run in video.get("title", {}).get("runs", [])]),
                        "channel": video.get("ownerText", {}).get("runs", [{}])[0].get("text", ""),
                        "channel_id": video.get("ownerEndpoint", {}).get("browseEndpoint", {}).get("browseId", ""),
                        "view_count": video.get("viewCountText", {}).get("simpleText", "0 views"),
                        "duration": video.get("lengthText", {}).get("simpleText", ""),
                        "published_time": video.get("publishedTimeText", {}).get("simpleText", ""),
                        "thumbnail": video.get("thumbnail", {}).get("thumbnails", [{}])[0].get("url", ""),
                        "is_live": any("BADGE_STYLE_TYPE_LIVE_NOW" in str(badge) for badge in video.get("badges", [])),
                        "type": "video"
                    })
    
    except Exception as e:
        print(f"Error parsing search response: {e}")
    
    return videos

def parse_comments_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """Parse comments response"""
    comments = []
    continuation = None
    
    try:
        # Simplified parsing - just extract any comment-like data
        # Look for comments in the response
        def find_comments(data, depth=0):
            if depth > 5:  # Limit recursion depth
                return []
            
            found = []
            if isinstance(data, dict):
                # Check if this looks like a comment
                if all(key in data for key in ["authorText", "contentText"]):
                    found.append({
                        "id": data.get("commentId", ""),
                        "author": data.get("authorText", {}).get("simpleText", ""),
                        "content": "".join([run.get("text", "") for run in data.get("contentText", {}).get("runs", [])]),
                        "like_count": data.get("likeCount", 0),
                        "published_time": data.get("publishedTimeText", {}).get("simpleText", "")
                    })
                
                # Recursively search nested structures
                for value in data.values():
                    found.extend(find_comments(value, depth + 1))
            
            elif isinstance(data, list):
                for item in data:
                    found.extend(find_comments(item, depth + 1))
            
            return found
        
        comments = find_comments(response)
        
        # Look for continuation token
        import json
        response_str = json.dumps(response)
        if "continuation" in response_str:
            # Simplified: extract continuation from response
            import re
            continuation_match = re.search(r'"continuation":"([^"]+)"', response_str)
            if continuation_match:
                continuation = continuation_match.group(1)
    
    except Exception as e:
        print(f"Error parsing comments: {e}")
    
    return {
        "comments": comments[:100],  # Limit to 100 comments
        "continuation": continuation,
        "has_more": bool(continuation)
    }