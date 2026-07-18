"""Error handling utilities for OPNsense MCP Server"""

import functools
import json
from typing import Any, Callable, Dict

import requests


class OPNsenseError(Exception):
    """Base exception for OPNsense MCP errors"""

    def __init__(self, message: str, details: Dict[str, Any] = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)


class ConfigurationError(OPNsenseError):
    """Raised when configuration is invalid or missing"""

    pass


class ConnectionError(OPNsenseError):
    """Raised when connection to OPNsense fails"""

    pass


class ValidationError(OPNsenseError):
    """Raised when input validation fails"""

    pass


class APIError(OPNsenseError):
    """Raised when OPNsense API returns an error"""

    def __init__(self, message: str, status_code: int = None, details: Dict[str, Any] = None):
        self.status_code = status_code
        super().__init__(message, details)


def format_error_response(error: Exception) -> Dict[str, Any]:
    """
    Format an exception into a consistent error response structure.

    Args:
        error: The exception to format

    Returns:
        Dictionary with error details suitable for MCP response
    """
    if isinstance(error, OPNsenseError):
        return {
            "error": True,
            "error_type": error.__class__.__name__,
            "message": error.message,
            "details": error.details,
        }
    elif isinstance(error, requests.exceptions.ConnectionError):
        return {
            "error": True,
            "error_type": "ConnectionError",
            "message": "Failed to connect to OPNsense. Check that the host is reachable.",
            "details": {"original_error": str(error)},
        }
    elif isinstance(error, requests.exceptions.HTTPError):
        status_code = error.response.status_code if error.response else None
        message = _get_http_error_message(status_code)
        return {
            "error": True,
            "error_type": "HTTPError",
            "message": message,
            "details": {
                "status_code": status_code,
                "original_error": str(error),
            },
        }
    elif isinstance(error, requests.exceptions.Timeout):
        return {
            "error": True,
            "error_type": "TimeoutError",
            "message": "Request to OPNsense timed out",
            "details": {"original_error": str(error)},
        }
    else:
        return {
            "error": True,
            "error_type": error.__class__.__name__,
            "message": str(error),
            "details": {},
        }


def _get_http_error_message(status_code: int) -> str:
    """Get a human-readable message for HTTP status codes"""
    messages = {
        400: "Bad request - check your parameters",
        401: "Authentication failed - check API key and secret",
        403: "Access forbidden - API key may lack required permissions",
        404: "Resource not found - check the UUID or identifier",
        500: "OPNsense internal server error",
        502: "Bad gateway - OPNsense may be restarting",
        503: "Service unavailable - OPNsense may be overloaded",
    }
    return messages.get(status_code, f"HTTP error {status_code}")


def handle_sdk_error(func: Callable) -> Callable:
    """
    Decorator to handle SDK errors and convert them to structured responses.

    This decorator wraps SDK calls and catches common exceptions,
    converting them to a consistent error format for MCP responses.

    Args:
        func: The function to wrap

    Returns:
        Wrapped function that returns error dict on failure
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Dict[str, Any]:
        try:
            result = func(*args, **kwargs)
            # If the result is already a dict with success/error info, return as-is
            if isinstance(result, dict):
                return result
            return {"success": True, "data": result}
        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.HTTPError,
            requests.exceptions.Timeout,
            OPNsenseError,
        ) as e:
            return format_error_response(e)
        except json.JSONDecodeError as e:
            return {
                "error": True,
                "error_type": "JSONDecodeError",
                "message": "Failed to parse response from OPNsense",
                "details": {"original_error": str(e)},
            }
        except Exception as e:
            return format_error_response(e)

    return wrapper


def require_uuid(uuid: str, resource_name: str = "resource") -> None:
    """
    Validate that a UUID is provided.

    Args:
        uuid: The UUID to validate
        resource_name: Name of the resource for error message

    Raises:
        ValidationError: If UUID is empty or None
    """
    if not uuid or not uuid.strip():
        raise ValidationError(f"UUID is required for {resource_name}")
