"""
External API Tool
Allows the MCP server to call any external REST API on behalf of the AI model.
"""

import urllib.request
import urllib.error
import json
import logging

logger = logging.getLogger(__name__)


def handle_api_tool(input_data: dict) -> dict:
    """
    Execute an HTTP request to an external API.

    Args:
        input_data (dict): {
            "url": str,           # Required
            "method": str,        # "GET" or "POST", default "GET"
            "headers": dict,      # Optional HTTP headers
            "body": dict          # Optional body for POST
        }

    Returns:
        dict: { "status_code": int, "data": any, "error": str|None }
    """
    url = input_data.get("url")
    if not url:
        return {"status_code": 400, "data": None, "error": "Missing required field: 'url'"}

    method = input_data.get("method", "GET").upper()
    headers = input_data.get("headers", {})
    body = input_data.get("body", None)

    # Default content-type for POST
    if method == "POST" and "Content-Type" not in headers:
        headers["Content-Type"] = "application/json"

    try:
        encoded_body = None
        if body and method == "POST":
            encoded_body = json.dumps(body).encode("utf-8")

        req = urllib.request.Request(url, data=encoded_body, headers=headers, method=method)

        with urllib.request.urlopen(req, timeout=10) as response:
            status_code = response.getcode()
            raw = response.read().decode("utf-8")

            # Try to parse JSON response
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                data = raw

            logger.info(f"API call to {url} returned {status_code}")
            return {"status_code": status_code, "data": data, "error": None}

    except urllib.error.HTTPError as e:
        logger.error(f"HTTP error calling {url}: {e.code} {e.reason}")
        return {"status_code": e.code, "data": None, "error": f"HTTP {e.code}: {e.reason}"}

    except urllib.error.URLError as e:
        logger.error(f"URL error calling {url}: {e.reason}")
        return {"status_code": 0, "data": None, "error": f"URL error: {e.reason}"}

    except Exception as e:
        logger.error(f"Unexpected error calling {url}: {str(e)}")
        return {"status_code": 500, "data": None, "error": str(e)}
