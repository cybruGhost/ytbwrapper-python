"""
YouTube client configurations
"""
from dataclasses import dataclass
from typing import Optional
import random

@dataclass
class YouTubeClient:
    name: str
    version: str
    user_agent: str
    api_key: str
    base_url: str = "https://www.youtube.com/youtubei/v1"
    key_param: str = "key"
    
    @property
    def headers(self) -> dict:
        return {
            "User-Agent": self.user_agent,
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
            "Content-Type": "application/json",
            "Origin": "https://www.youtube.com",
            "Referer": "https://www.youtube.com/",
        }

class ClientManager:
    """Manage multiple YouTube clients"""
    
    def __init__(self):
        from config.settings import settings
        self.clients = []
        self._init_clients(settings)
    
    def _init_clients(self, settings):
        """Initialize clients from settings"""
        for client_name, config in settings.CLIENT_CONFIGS.items():
            for api_key in settings.YOUTUBE_API_KEYS:
                self.clients.append(
                    YouTubeClient(
                        name=client_name,
                        version=config["client_version"],
                        user_agent=config["user_agent"],
                        api_key=api_key
                    )
                )
    
    def get_random_client(self) -> YouTubeClient:
        """Get a random client for load balancing"""
        return random.choice(self.clients)
    
    def get_client_by_name(self, name: str) -> Optional[YouTubeClient]:
        """Get client by name"""
        for client in self.clients:
            if client.name == name:
                return client
        return None