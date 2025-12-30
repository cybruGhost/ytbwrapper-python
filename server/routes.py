"""
API routes - NO CIRCULAR IMPORTS
"""
from fastapi import APIRouter, Query, HTTPException, Depends
from typing import Optional, List, Callable
from core.api_client import YouTubeAPIClient

def create_router(get_api_client_func: Callable[[], YouTubeAPIClient]) -> APIRouter:
    """Create router with dependency injection - avoids circular imports"""
    router = APIRouter()
    
    # VIDEO ENDPOINTS
    @router.get("/video/{video_id}")
    async def get_video(
        video_id: str,
        include_comments: bool = False,
        include_transcript: bool = False,
        include_streams: bool = False,
        include_all_details: bool = False,
        client: str = "WEB",
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get video details"""
        try:
            result = api_client.video.get_video(
                video_id,
                include_comments=include_comments,
                include_transcript=include_transcript,
                include_streams=include_streams,
                include_all_details=include_all_details,
                client_name=client
            )
            return {"success": True, "data": result}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.get("/search")
    async def search(
        query: str,
        max_results: int = Query(20, ge=1, le=100),
        client: str = "WEB",
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Search videos"""
        try:
            results = api_client.search.search_videos(
                query,
                max_results=max_results,
                client_name=client
            )
            return {
                "success": True,
                "query": query,
                "count": len(results),
                "results": results
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # AUDIO ENDPOINTS
    @router.get("/audio/{video_id}")
    async def get_audio_stream(
        video_id: str,
        quality: str = Query("best", pattern="^(best|medium|low)$"),
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get audio stream URL or redirect to audio"""
        try:
            # Get best audio stream
            audio_stream = api_client.video.get_best_audio_stream(video_id)
            
            if not audio_stream:
                raise HTTPException(status_code=404, detail="No audio stream available")
            
            # Get direct URL
            audio_url = audio_stream.get("url")
            
            if not audio_url:
                # If no direct URL, return stream info
                return {
                    "success": True,
                    "video_id": video_id,
                    "audio_info": {
                        "itag": audio_stream.get("itag"),
                        "bitrate": audio_stream.get("bitrate"),
                        "mime_type": audio_stream.get("mime_type"),
                        "content_length": audio_stream.get("content_length"),
                        "approx_duration_ms": audio_stream.get("approx_duration_ms")
                    },
                    "message": "Audio URL not directly available (signature protected)"
                }
            
            # Return URL for streaming
            return {
                "success": True,
                "video_id": video_id,
                "audio_url": audio_url,
                "content_type": audio_stream.get("mime_type", "audio/mp4"),
                "content_length": audio_stream.get("content_length")
            }
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.get("/audio/info/{video_id}")
    async def get_audio_info(
        video_id: str,
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get detailed audio stream information"""
        try:
            streams_data = api_client.video.get_video_streams(video_id)
            audio_streams = streams_data.get("audio_only", [])
            
            if not audio_streams:
                raise HTTPException(status_code=404, detail="No audio streams available")
            
            # Sort by quality
            audio_streams.sort(key=lambda x: int(x.get("bitrate", 0)), reverse=True)
            
            return {
                "success": True,
                "video_id": video_id,
                "available_streams": len(audio_streams),
                "streams": audio_streams,
                "recommended": audio_streams[0] if audio_streams else None
            }
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # MUSIC SEARCH ENDPOINT
    @router.get("/search/music")
    async def search_music(
        query: str,
        max_results: int = Query(20, ge=1, le=50),
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Search for music with audio stream info"""
        try:
            # Search for music
            results = api_client.search.search_music(query, max_results)
            
            # Enhance with audio info
            for video in results:
                video_id = video.get("id")
                if video_id:
                    audio_stream = api_client.video.get_best_audio_stream(video_id)
                    video["has_audio"] = bool(audio_stream)
                    if audio_stream:
                        video["audio_bitrate"] = audio_stream.get("bitrate")
                        video["audio_duration"] = audio_stream.get("approx_duration_ms")
            
            return {
                "success": True,
                "query": query,
                "count": len(results),
                "results": results
            }
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # CHANNEL ENDPOINTS
    @router.get("/channel/{channel_id}")
    async def get_channel(
        channel_id: str,
        include_videos: bool = False,
        client: str = "WEB",
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get channel details"""
        try:
            if not api_client.channel:
                raise HTTPException(status_code=501, detail="Channel endpoint not implemented")
            
            result = api_client.channel.get_channel(
                channel_id,
                include_videos=include_videos,
                client_name=client
            )
            return {"success": True, "data": result}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # COMMENTS ENDPOINTS
    @router.get("/comments/{video_id}")
    async def get_comments(
        video_id: str,
        max_comments: int = Query(100, ge=1, le=1000),
        sort_by: str = Query("top", pattern="^(top|new)$"),
        client: str = "WEB",
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get video comments"""
        try:
            comments_data = api_client.comments.get_comments(
                video_id,
                max_comments=max_comments,
                sort_by=sort_by,
                client_name=client
            )
            return {
                "success": True,
                "video_id": video_id,
                **comments_data
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # PLAYLIST ENDPOINTS
    @router.get("/playlist/{playlist_id}")
    async def get_playlist(
        playlist_id: str,
        max_videos: int = Query(50, ge=1, le=500),
        client: str = "WEB",
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get playlist details"""
        try:
            if not api_client.playlist:
                raise HTTPException(status_code=501, detail="Playlist endpoint not implemented")
            
            result = api_client.playlist.get_playlist(
                playlist_id,
                max_videos=max_videos,
                client_name=client
            )
            return {"success": True, "data": result}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # BATCH OPERATIONS
    @router.post("/batch/videos")
    async def batch_get_videos(
        video_ids: List[str],
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get multiple videos at once"""
        try:
            if len(video_ids) > 50:
                raise HTTPException(status_code=400, detail="Maximum 50 videos per batch")
            
            results = api_client.batch_get_videos(video_ids)
            return {
                "success": True,
                "count": len(results),
                "results": results
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # STREAMS ENDPOINT
    @router.get("/streams/{video_id}")
    async def get_video_streams(
        video_id: str,
        api_client: YouTubeAPIClient = Depends(get_api_client_func)
    ):
        """Get video streaming data"""
        try:
            streams = api_client.video.get_video_streams(video_id)
            return {"success": True, "data": streams}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    return router