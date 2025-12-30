"""
Dependency injection for the API
"""
from fastapi import HTTPException
from core.api_client import YouTubeAPIClient

# Global API client instance
api_client = None

def get_api_client() -> YouTubeAPIClient:
    """Dependency to get API client"""
    global api_client
    if api_client is None:
        raise HTTPException(status_code=503, detail="API client not available")
    return api_client

def set_api_client(client: YouTubeAPIClient):
    """Set the API client (called from app startup)"""
    global api_client
    api_client = client