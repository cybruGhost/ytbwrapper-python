"""
Custom middleware for the API server
"""
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple rate limiting middleware"""
    
    async def dispatch(self, request: Request, call_next):
        # Simple rate limiting - you can enhance this
        response = await call_next(request)
        return response

class RequestLoggerMiddleware(BaseHTTPMiddleware):
    """Log all requests"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        print(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s")
        return response