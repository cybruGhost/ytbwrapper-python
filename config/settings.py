"""
Configuration settings for the YouTube API wrapper
"""
import os
from pathlib import Path
from typing import Dict, List
import json

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings:
    # API Configuration
    YOUTUBE_API_KEYS = [
        "AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8",
        "AIzaSyC9XL3ZjWddXya6X74dJoCTL-WEYFDNX30",
    ]
    
    # Client configurations
    CLIENT_CONFIGS = {
        "WEB": {
            "client_name": "WEB",
            "client_version": "2.20240401.00.00",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        },
        "ANDROID": {
            "client_name": "ANDROID",
            "client_version": "19.05.35",
            "user_agent": "com.google.android.youtube/19.05.35 (Linux; U; Android 11) gzip"
        },
        "IOS": {
            "client_name": "IOS",
            "client_version": "19.05.35",
            "user_agent": "com.google.ios.youtube/19.05.35 (iPhone14,3; U; CPU iOS 15_6 like Mac OS X)"
        }
    }
    
    # Request settings
    MAX_RETRIES = 5
    REQUEST_TIMEOUT = 30
    RATE_LIMIT_DELAY = 0.5  # seconds between requests
    
    # Cache settings
    CACHE_ENABLED = True
    CACHE_TTL = 3600  # 1 hour
    CACHE_DIR = BASE_DIR / "data" / "cache"
    
    # Database settings
    DATABASE_URL = f"sqlite:///{BASE_DIR}/data/youtube_api.db"
    
    # Server settings
    SERVER_HOST = "0.0.0.0"
    SERVER_PORT = 8000
    DEBUG_MODE = True
    
    # Logging
    LOG_LEVEL = "INFO"
    LOG_FILE = BASE_DIR / "logs" / "api.log"
    
    # Security
    ALLOWED_ORIGINS = ["*"]
    API_KEYS = []  # Your own API keys for your wrapper
    
    @classmethod
    def load_from_env(cls):
        """Load settings from environment variables"""
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        cls.YOUTUBE_API_KEYS = os.getenv("YOUTUBE_API_KEYS", cls.YOUTUBE_API_KEYS).split(",")
        cls.SERVER_PORT = int(os.getenv("SERVER_PORT", cls.SERVER_PORT))
        cls.DEBUG_MODE = os.getenv("DEBUG_MODE", str(cls.DEBUG_MODE)).lower() == "true"
        
settings = Settings()