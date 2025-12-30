"""
Cache management for API responses
"""
import json
import pickle
import hashlib
import time
from pathlib import Path
from typing import Any, Optional
from config.settings import settings

class CacheManager:
    """Manage API response caching"""
    
    def __init__(self):
        self.cache_dir = settings.CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.memory_cache = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get cached value"""
        # Check memory cache first
        if key in self.memory_cache:
            data, timestamp = self.memory_cache[key]
            if time.time() - timestamp < settings.CACHE_TTL:
                return data
        
        # Check file cache
        cache_file = self.cache_dir / f"{key}.json"
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # Check TTL
                if time.time() - data.get('_timestamp', 0) < settings.CACHE_TTL:
                    # Update memory cache
                    self.memory_cache[key] = (data['data'], data['_timestamp'])
                    return data['data']
                else:
                    # Cache expired
                    cache_file.unlink(missing_ok=True)
                    if key in self.memory_cache:
                        del self.memory_cache[key]
            except Exception:
                pass
        
        return None
    
    def set(self, key: str, data: Any):
        """Set cache value"""
        timestamp = time.time()
        
        # Memory cache
        self.memory_cache[key] = (data, timestamp)
        
        # File cache
        cache_file = self.cache_dir / f"{key}.json"
        try:
            cache_data = {
                'data': data,
                '_timestamp': timestamp,
                '_key': key
            }
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def clear(self, pattern: str = "*"):
        """Clear cache"""
        if pattern == "*":
            self.memory_cache.clear()
            for file in self.cache_dir.glob("*.json"):
                file.unlink(missing_ok=True)
    
    def get_size(self) -> int:
        """Get cache size"""
        return len(list(self.cache_dir.glob("*.json")))