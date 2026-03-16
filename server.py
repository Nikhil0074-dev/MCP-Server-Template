"""
MCP Server Template - Main Entry Point
Supports Model Context Protocol for AI tool integration
"""

import json
import logging
import asyncio
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from tools.api_tool import handle_api_tool
from utils.logger import setup_logger
from utils.helpers import parse_request_body, build_response

# Load config
with open("config/server_config.json") as f:
    config = json.load(f)

logger = setup_logger(config.get("log_level", "INFO"))

# Tool Registry
TOOL_REGISTRY = {
    "external_api": handle_api_tool,
}


class MCPRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        logger.info(f"[HTTP] {format % args}")

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/health":
            self._send_json(200, {"status": "ok", "server": "MCP Server Template"})

        elif parsed.path == "/tools":
            tools_list = [
                {
                    "name": "external_api",
                    "description": "Call an external REST API endpoint",
                    "input_schema": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string", "description": "Target API URL"},
                            "method": {"type": "string", "enum": ["GET", "POST"], "default": "GET"},
                            "headers": {"type": "object", "description": "Optional HTTP headers"},
                            "body": {"type": "object", "description": "Optional request body (POST)"},
                        },
                        "required": ["url"],
                    },
                }
            ]
            self._send_json(200, {"tools": tools_list})

        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path == "/execute":
            body = parse_request_body(self)
            if not body:
                self._send_json(400, {"error": "Invalid or missing JSON body"})
                return

            tool_name = body.get("tool")
            tool_input = body.get("input", {})

            if tool_name not in TOOL_REGISTRY:
                self._send_json(404, {"error": f"Tool '{tool_name}' not found"})
                return

            logger.info(f"Executing tool: {tool_name} with input: {tool_input}")
            result = TOOL_REGISTRY[tool_name](tool_input)
            logger.info(f"Tool '{tool_name}' executed successfully")
            self._send_json(200, {"tool": tool_name, "result": result})

        else:
            self._send_json(404, {"error": "Not found"})

    def _send_json(self, status_code, data):
        response = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


def run():
    port = config.get("server_port", 8000)
    server = HTTPServer(("0.0.0.0", port), MCPRequestHandler)
    logger.info(f"MCP Server started on port {port}")
    logger.info(f"Available tools: {list(TOOL_REGISTRY.keys())}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server shutting down...")
        server.server_close()


if __name__ == "__main__":
    run()
