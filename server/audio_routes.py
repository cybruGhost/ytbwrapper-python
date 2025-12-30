"""
Audio streaming routes for music playback
"""
from fastapi import APIRouter, Query, HTTPException, Depends
from fastapi.responses import StreamingResponse, RedirectResponse
from typing import Optional
import requests
from core.api_client import YouTubeAPIClient
from server.app import get_api_client

router = APIRouter()

@router.get("/audio/{video_id}")
async def get_audio_stream(
    video_id: str,
    quality: str = Query("best", regex="^(best|medium|low)$"),
    api_client: YouTubeAPIClient = Depends(get_api_client)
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
                "message": "Use /audio/stream/{video_id} to stream the audio"
            }
        
        # Redirect to audio URL
        return RedirectResponse(url=audio_url)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/audio/stream/{video_id}")
async def stream_audio(
    video_id: str,
    api_client: YouTubeAPIClient = Depends(get_api_client)
):
    """Stream audio directly through the API"""
    try:
        # Get audio stream URL
        audio_stream = api_client.video.get_best_audio_stream(video_id)
        
        if not audio_stream or not audio_stream.get("url"):
            raise HTTPException(status_code=404, detail="No audio stream available")
        
        audio_url = audio_stream["url"]
        
        # Stream the audio
        response = requests.get(audio_url, stream=True)
        
        # Return as streaming response
        return StreamingResponse(
            response.iter_content(chunk_size=8192),
            media_type=audio_stream.get("mime_type", "audio/mp4"),
            headers={
                "Content-Length": audio_stream.get("content_length", ""),
                "Content-Type": audio_stream.get("mime_type", "audio/mp4"),
                "Accept-Ranges": "bytes"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/audio/info/{video_id}")
async def get_audio_info(
    video_id: str,
    api_client: YouTubeAPIClient = Depends(get_api_client)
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

@router.get("/search/music")
async def search_music(
    query: str,
    max_results: int = Query(20, ge=1, le=50),
    api_client: YouTubeAPIClient = Depends(get_api_client)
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