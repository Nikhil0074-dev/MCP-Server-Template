# MCP Server Template

A production-ready starter framework for building **Model Context Protocol (MCP)** compatible servers in both **Python** and **Node.js**.

---

## Features

-  Full MCP-compatible HTTP server (Python + Node.js)
-  External API tool — call any REST API from your AI model
-  Tool registry system — easily add new tools
-  Structured logging to console + file
-  Config-driven setup via `server_config.json`
-  Unit tests for both Python and Node.js
-  Modular, scalable architecture

---

## Project Structure

```
MCP-Server-Template/
│
├── server.py                  # Python MCP server entry point
├── package.json               # Node.js project config
│
├── tools/
│   ├── __init__.py
│   └── api_tool.py            # External API tool (Python)
│
├── js/
│   ├── server.js              # Node.js MCP server entry point
│   ├── tools/
│   │   └── apiTool.js         # External API tool (JS)
│   ├── utils/
│   │   ├── logger.js
│   │   └── helpers.js
│   └── tests/
│       └── test_tools.js
│
├── api/                       # (reserved for future API wrappers)
├── config/
│   └── server_config.json     # Server configuration
├── utils/
│   ├── logger.py
│   └── helpers.py
├── tests/
│   └── test_tools.py          # Python unit tests
└── logs/
    └── server.log             # Auto-generated log file
```

---

## Quick Start

### Python

```bash
# No dependencies required (uses stdlib only)
python server.py
```

### Node.js

```bash
# No npm packages required (uses stdlib only)
node js/server.js
```

Both servers start on **port 8000** by default.

---

## API Endpoints

### `GET /health`
Returns server status.

```json
{ "status": "ok", "server": "MCP Server Template" }
```

### `GET /tools`
Lists all registered tools and their input schemas.

```json
{
  "tools": [
    {
      "name": "external_api",
      "description": "Call an external REST API endpoint",
      "input_schema": { ... }
    }
  ]
}
```

### `POST /execute`
Executes a tool by name.

**Request body:**
```json
{
  "tool": "external_api",
  "input": {
    "url": "https://jsonplaceholder.typicode.com/posts/1",
    "method": "GET"
  }
}
```

**Response:**
```json
{
  "tool": "external_api",
  "result": {
    "status_code": 200,
    "data": { "id": 1, "title": "..." },
    "error": null
  }
}
```

---

## External API Tool

The built-in `external_api` tool supports:

| Field     | Type   | Description                  |
|-----------|--------|------------------------------|
| `url`     | string | Target API URL               |
| `method`  | string | `GET` or `POST` (default GET)|
| `headers` | object | Custom HTTP headers          |
| `body`    | object | Request body for POST calls  |

### Example — GET request

```json
{
  "tool": "external_api",
  "input": {
    "url": "https://api.open-meteo.com/v1/forecast?latitude=17.38&longitude=78.47&current_weather=true"
  }
}
```

### Example — POST request

```json
{
  "tool": "external_api",
  "input": {
    "url": "https://httpbin.org/post",
    "method": "POST",
    "headers": { "X-Custom-Header": "my-value" },
    "body": { "name": "MCP", "version": 1 }
  }
}
```

---

## Configuration

Edit `config/server_config.json`:

```json
{
  "server_port": 8000,
  "log_level": "INFO",
  "request_timeout_seconds": 10,
  "allowed_methods": ["GET", "POST"],
  "cors_enabled": true,
  "version": "1.0.0"
}
```

---

## Running Tests

### Python
```bash
python -m pytest tests/
# or
python -m unittest tests/test_tools.py
```

### Node.js
```bash
node --test js/tests/test_tools.js
```

---

## Adding a New Tool

1. **Python**: Create `tools/my_tool.py` with a `handle_my_tool(input_data)` function.
2. Register it in `server.py`:
   ```python
   from tools.my_tool import handle_my_tool
   TOOL_REGISTRY["my_tool"] = handle_my_tool
   ```
3. **Node.js**: Create `js/tools/myTool.js` with an `async handleMyTool(inputData)` function.
4. Register it in `js/server.js`:
   ```js
   const { handleMyTool } = require("./tools/myTool");
   TOOL_REGISTRY["my_tool"] = handleMyTool;
   ```
