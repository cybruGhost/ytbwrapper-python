"""
Rate limiting for API requests
"""
import time
import threading
from collections import deque
from config.settings import settings

class RateLimiter:
    """Rate limiter for API requests"""
    
    def __init__(self, max_requests: int = 10, time_window: float = 1.0):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = deque()
        self.lock = threading.Lock()
        self.last_request_time = 0
    
    def wait(self):
        """Wait if rate limit would be exceeded"""
        with self.lock:
            current_time = time.time()
            
            # Remove old requests
            while self.requests and current_time - self.requests[0] > self.time_window:
                self.requests.popleft()
            
            # Check if we can make a request
            if len(self.requests) >= self.max_requests:
                # Need to wait
                wait_time = self.time_window - (current_time - self.requests[0])
                if wait_time > 0:
                    time.sleep(wait_time)
                    current_time = time.time()
                    # Remove old requests again after waiting
                    while self.requests and current_time - self.requests[0] > self.time_window:
                        self.requests.popleft()
            
            # Add current request
            self.requests.append(current_time)
            self.last_request_time = current_time
            
            # Add additional delay if specified
            if settings.RATE_LIMIT_DELAY > 0:
                time.sleep(settings.RATE_LIMIT_DELAY)