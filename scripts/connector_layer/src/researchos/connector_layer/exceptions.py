class ConnectorBaseException(Exception):
    """Base exception for all connector-related errors."""

class RateLimitExceededError(ConnectorBaseException):
    """Raised when an API rate limit is hit (e.g., HTTP 429)."""

class APIUnavailableError(ConnectorBaseException):
    """Raised when an API is down (e.g., HTTP 502, 503, 504)."""

class MalformedResponseError(ConnectorBaseException):
    """Raised when the API response cannot be parsed into JSON."""
