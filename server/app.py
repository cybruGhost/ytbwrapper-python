"""
FastAPI server for the YouTube API wrapper - NO CIRCULAR IMPORTS
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime
from typing import Optional

from config.settings import settings
from core.api_client import YouTubeAPIClient

# Create FastAPI app
app = FastAPI(
    title="YouTube API Wrapper",
    description="Self-hosted YouTube API wrapper",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG_MODE else None,
    redoc_url="/redoc" if settings.DEBUG_MODE else None
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global API client instance
api_client: Optional[YouTubeAPIClient] = None

def get_api_client() -> YouTubeAPIClient:
    """Dependency to get API client - defined HERE in app.py"""
    global api_client
    if api_client is None:
        raise HTTPException(status_code=503, detail="API client not available")
    return api_client

@app.on_event("startup")
async def startup_event():
    """Initialize the API client on startup"""
    global api_client
    api_client = YouTubeAPIClient()
    
    # Ensure cache directory exists
    settings.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create and include routes dynamically to avoid circular imports
    from server.routes import create_router
    api_router = create_router(get_api_client)
    app.include_router(api_router, prefix="/api/v1")
    
    print(f"?? YouTube API Wrapper started on http://{settings.SERVER_HOST}:{settings.SERVER_PORT}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global api_client
    if api_client:
        api_client.clear_cache()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "YouTube API Wrapper",
        "version": "1.0.0",
        "docs": "/docs" if settings.DEBUG_MODE else None,
        "endpoints": [
            "/api/v1/video/{id}",
            "/api/v1/search",
            "/api/v1/channel/{id}",
            "/api/v1/comments/{video_id}",
            "/api/v1/playlist/{id}"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    global api_client
    status = "healthy" if api_client else "starting"
    client_count = len(api_client.client_manager.clients) if api_client else 0
    
    return {
        "status": status,
        "timestamp": datetime.now().isoformat(),
        "cache_enabled": settings.CACHE_ENABLED,
        "client_count": client_count
    }

@app.get("/stats")
async def get_stats():
    """Get API statistics"""
    global api_client
    if not api_client:
        raise HTTPException(status_code=503, detail="API client not initialized")
    
    return api_client.get_stats()

if __name__ == "__main__":
    uvicorn.run(
        app,
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG_MODE
    )
