"""
Error handling for the API wrapper
"""
from typing import Optional

class APIError(Exception):
    """Base API error"""
    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class RetryExhaustedError(APIError):
    """All retry attempts failed"""
    pass

class InvalidResponseError(APIError):
    """Invalid response from API"""
    pass

class RateLimitError(APIError):
    """Rate limit exceeded"""
    pass

def handle_api_error(error: Exception) -> dict:
    """Handle API errors gracefully"""
    if isinstance(error, APIError):
        return {
            "error": True,
            "message": error.message,
            "status_code": error.status_code or 500
        }
    else:
        return {
            "error": True,
            "message": str(error),
            "status_code": 500
        }