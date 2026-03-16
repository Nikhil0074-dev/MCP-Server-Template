/**
 * MCP Server Template - Node.js Entry Point
 * Mirrors the Python server with Express-based routing
 */

const http = require("http");
const fs = require("fs");
const path = require("path");

const { handleApiTool } = require("./tools/apiTool");
const { setupLogger } = require("./utils/logger");
const { parseRequestBody, buildResponse } = require("./utils/helpers");

// Load config
const config = JSON.parse(
  fs.readFileSync(path.join(__dirname, "../config/server_config.json"), "utf-8")
);

const logger = setupLogger(config.log_level || "INFO");

// Tool Registry
const TOOL_REGISTRY = {
  external_api: handleApiTool,
};

const TOOLS_LIST = [
  {
    name: "external_api",
    description: "Call an external REST API endpoint",
    input_schema: {
      type: "object",
      properties: {
        url: { type: "string", description: "Target API URL" },
        method: { type: "string", enum: ["GET", "POST"], default: "GET" },
        headers: { type: "object", description: "Optional HTTP headers" },
        body: { type: "object", description: "Optional request body (POST)" },
      },
      required: ["url"],
    },
  },
];

// Create server
const server = http.createServer(async (req, res) => {
  const sendJSON = (statusCode, data) => {
    const body = JSON.stringify(data, null, 2);
    res.writeHead(statusCode, {
      "Content-Type": "application/json",
      "Content-Length": Buffer.byteLength(body),
    });
    res.end(body);
  };

  logger.info(`[HTTP] ${req.method} ${req.url}`);

  // GET /health
  if (req.method === "GET" && req.url === "/health") {
    return sendJSON(200, { status: "ok", server: "MCP Server Template (Node.js)" });
  }

  // GET /tools
  if (req.method === "GET" && req.url === "/tools") {
    return sendJSON(200, { tools: TOOLS_LIST });
  }

  // POST /execute
  if (req.method === "POST" && req.url === "/execute") {
    let body;
    try {
      body = await parseRequestBody(req);
    } catch {
      return sendJSON(400, { error: "Invalid or missing JSON body" });
    }

    const toolName = body.tool;
    const toolInput = body.input || {};

    if (!TOOL_REGISTRY[toolName]) {
      return sendJSON(404, { error: `Tool '${toolName}' not found` });
    }

    logger.info(`Executing tool: ${toolName}`);
    try {
      const result = await TOOL_REGISTRY[toolName](toolInput);
      logger.info(`Tool '${toolName}' executed successfully`);
      return sendJSON(200, { tool: toolName, result });
    } catch (err) {
      logger.error(`Tool '${toolName}' failed: ${err.message}`);
      return sendJSON(500, { error: err.message });
    }
  }

  sendJSON(404, { error: "Not found" });
});

const PORT = config.server_port || 8000;
server.listen(PORT, () => {
  logger.info(`MCP Server (Node.js) started on port ${PORT}`);
  logger.info(`Available tools: ${Object.keys(TOOL_REGISTRY).join(", ")}`);
});

module.exports = server;
