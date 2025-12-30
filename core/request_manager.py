"""
Advanced request management with retry, fallback, and error handling
"""
import time
import hashlib
import json
from typing import Dict, Any, Optional, Tuple
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.settings import settings
from core.error_handler import APIError, RetryExhaustedError
from core.rate_limiter import RateLimiter
from core.cache_manager import CacheManager

class RequestManager:
    """Advanced request manager with retry, fallback, and caching"""
    
    def __init__(self):
        self.session = self._create_session()
        self.cache = CacheManager()
        self.rate_limiter = RateLimiter()
        self.client_manager = None  # Will be set externally
        self.request_history = []
        
    def _create_session(self) -> requests.Session:
        """Create a session with retry strategy"""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=settings.MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"]
        )
        
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=100,
            pool_maxsize=100
        )
        
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def make_request(
        self,
        endpoint: str,
        data: Dict[str, Any],
        client_name: str = None,
        use_cache: bool = True,
        force_refresh: bool = False
    ) -> Dict[str, Any]:
        """Make a request with all fallback mechanisms"""
        
        # Generate cache key
        cache_key = self._generate_cache_key(endpoint, data, client_name)
        
        # Check cache first
        if use_cache and not force_refresh:
            cached_response = self.cache.get(cache_key)
            if cached_response:
                return cached_response
        
        # Rate limiting
        self.rate_limiter.wait()
        
        # Try multiple clients if one fails
        response = None
        last_error = None
        
        clients_to_try = []
        if client_name:
            client = self.client_manager.get_client_by_name(client_name)
            if client:
                clients_to_try = [client]
        else:
            # Try different clients
            clients_to_try = self.client_manager.clients
        
        for client in clients_to_try:
            try:
                response = self._execute_request(client, endpoint, data)
                
                # Log successful request
                self._log_request(client, endpoint, "success")
                
                # Cache the response
                if use_cache:
                    self.cache.set(cache_key, response)
                
                return response
                
            except Exception as e:
                last_error = e
                self._log_request(client, endpoint, "error", str(e))
                continue
        
        # All clients failed
        raise RetryExhaustedError(
            f"All clients failed for endpoint {endpoint}. Last error: {last_error}"
        )
    
    def _execute_request(
        self,
        client: "YouTubeClient",
        endpoint: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a single request"""
        url = f"{client.base_url}/{endpoint}"
        
        # Build request body
        body = {
            "context": {
                "client": {
                    "clientName": client.name,
                    "clientVersion": client.version,
                    "hl": "en",
                    "gl": "US",
                }
            },
            **data
        }
        
        params = {
            client.key_param: client.api_key,
            "prettyPrint": "false"
        }
        
        response = self.session.post(
            url,
            params=params,
            json=body,
            headers=client.headers,
            timeout=settings.REQUEST_TIMEOUT
        )
        
        response.raise_for_status()
        return response.json()
    
    def _generate_cache_key(
        self,
        endpoint: str,
        data: Dict[str, Any],
        client_name: str = None
    ) -> str:
        """Generate a unique cache key"""
        key_data = {
            "endpoint": endpoint,
            "data": json.dumps(data, sort_keys=True),
            "client": client_name
        }
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def _log_request(
        self,
        client: "YouTubeClient",
        endpoint: str,
        status: str,
        error: str = None
    ):
        """Log request details"""
        log_entry = {
            "timestamp": time.time(),
            "client": client.name,
            "endpoint": endpoint,
            "status": status,
            "error": error
        }
        self.request_history.append(log_entry)
        
        # Keep only last 1000 entries
        if len(self.request_history) > 1000:
            self.request_history = self.request_history[-1000:]