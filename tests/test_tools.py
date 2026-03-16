"""
Test Suite for MCP Server Tools
Run with: python -m pytest tests/
"""

import unittest
from unittest.mock import patch, MagicMock
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from tools.api_tool import handle_api_tool
from utils.helpers import build_response, validate_tool_input


class TestApiTool(unittest.TestCase):

    def test_missing_url_returns_error(self):
        result = handle_api_tool({})
        self.assertEqual(result["status_code"], 400)
        self.assertIn("url", result["error"])

    @patch("tools.api_tool.urllib.request.urlopen")
    def test_successful_get_request(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = json.dumps({"id": 1, "name": "Test"}).encode()
        mock_response.__enter__ = lambda s: s
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_urlopen.return_value = mock_response

        result = handle_api_tool({"url": "https://api.example.com/data"})
        self.assertEqual(result["status_code"], 200)
        self.assertEqual(result["data"]["name"], "Test")
        self.assertIsNone(result["error"])

    @patch("tools.api_tool.urllib.request.urlopen")
    def test_successful_post_request(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.getcode.return_value = 201
        mock_response.read.return_value = json.dumps({"created": True}).encode()
        mock_response.__enter__ = lambda s: s
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_urlopen.return_value = mock_response

        result = handle_api_tool({
            "url": "https://api.example.com/create",
            "method": "POST",
            "body": {"name": "New Item"}
        })
        self.assertEqual(result["status_code"], 201)
        self.assertTrue(result["data"]["created"])

    @patch("tools.api_tool.urllib.request.urlopen")
    def test_http_error_handling(self, mock_urlopen):
        import urllib.error
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://api.example.com/error",
            code=404,
            msg="Not Found",
            hdrs=None,
            fp=None
        )

        result = handle_api_tool({"url": "https://api.example.com/error"})
        self.assertEqual(result["status_code"], 404)
        self.assertIsNotNone(result["error"])


class TestHelpers(unittest.TestCase):

    def test_build_response_success(self):
        resp = build_response(True, data={"key": "value"})
        self.assertTrue(resp["success"])
        self.assertEqual(resp["data"]["key"], "value")
        self.assertIsNone(resp["error"])

    def test_build_response_failure(self):
        resp = build_response(False, error="Something went wrong")
        self.assertFalse(resp["success"])
        self.assertEqual(resp["error"], "Something went wrong")

    def test_validate_tool_input_valid(self):
        is_valid, msg = validate_tool_input({"url": "http://x.com", "method": "GET"}, ["url"])
        self.assertTrue(is_valid)

    def test_validate_tool_input_missing_field(self):
        is_valid, msg = validate_tool_input({}, ["url"])
        self.assertFalse(is_valid)
        self.assertIn("url", msg)


if __name__ == "__main__":
    unittest.main()
