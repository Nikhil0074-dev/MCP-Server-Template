"""
Helper Utilities
Common helper functions for the MCP server.
"""

import json
import logging

logger = logging.getLogger(__name__)


def parse_request_body(handler) -> dict | None:
    """
    Read and parse the JSON body from an HTTP request handler.

    Args:
        handler: BaseHTTPRequestHandler instance

    Returns:
        dict or None
    """
    try:
        content_length = int(handler.headers.get("Content-Length", 0))
        if content_length == 0:
            return None
        raw = handler.rfile.read(content_length)
        return json.loads(raw.decode("utf-8"))
    except (json.JSONDecodeError, ValueError) as e:
        logger.warning(f"Failed to parse request body: {e}")
        return None


def build_response(success: bool, data=None, error: str = None) -> dict:
    """
    Standardized response builder.

    Args:
        success (bool): Whether the operation succeeded
        data: Response payload
        error (str): Error message if applicable

    Returns:
        dict
    """
    return {
        "success": success,
        "data": data,
        "error": error,
    }


def validate_tool_input(input_data: dict, required_fields: list) -> tuple[bool, str]:
    """
    Validate that required fields are present in tool input.

    Args:
        input_data (dict): The input dictionary to validate
        required_fields (list): List of required field names

    Returns:
        (bool, str): (is_valid, error_message)
    """
    missing = [f for f in required_fields if f not in input_data]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, ""
