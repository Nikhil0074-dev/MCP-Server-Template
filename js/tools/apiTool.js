/**
 * External API Tool (Node.js)
 * Executes HTTP requests to external REST APIs on behalf of the AI model.
 */

const https = require("https");
const http = require("http");
const { URL } = require("url");

/**
 * Handle an external API call.
 *
 * @param {Object} inputData
 * @param {string} inputData.url - Required. Target API URL.
 * @param {string} [inputData.method="GET"] - HTTP method.
 * @param {Object} [inputData.headers={}] - Optional headers.
 * @param {Object} [inputData.body] - Optional body for POST.
 * @returns {Promise<Object>} { status_code, data, error }
 */
async function handleApiTool(inputData) {
  const { url, method = "GET", headers = {}, body = null } = inputData;

  if (!url) {
    return { status_code: 400, data: null, error: "Missing required field: 'url'" };
  }

  return new Promise((resolve) => {
    let parsedUrl;
    try {
      parsedUrl = new URL(url);
    } catch {
      return resolve({ status_code: 400, data: null, error: "Invalid URL format" });
    }

    const isHttps = parsedUrl.protocol === "https:";
    const transport = isHttps ? https : http;

    const requestBody = body && method.toUpperCase() === "POST"
      ? JSON.stringify(body)
      : null;

    const options = {
      hostname: parsedUrl.hostname,
      port: parsedUrl.port || (isHttps ? 443 : 80),
      path: parsedUrl.pathname + parsedUrl.search,
      method: method.toUpperCase(),
      headers: {
        "Accept": "application/json",
        ...headers,
        ...(requestBody ? { "Content-Type": "application/json", "Content-Length": Buffer.byteLength(requestBody) } : {}),
      },
      timeout: 10000,
    };

    const req = transport.request(options, (res) => {
      let raw = "";
      res.on("data", (chunk) => (raw += chunk));
      res.on("end", () => {
        let data;
        try {
          data = JSON.parse(raw);
        } catch {
          data = raw;
        }
        resolve({ status_code: res.statusCode, data, error: null });
      });
    });

    req.on("error", (err) => {
      resolve({ status_code: 0, data: null, error: err.message });
    });

    req.on("timeout", () => {
      req.destroy();
      resolve({ status_code: 0, data: null, error: "Request timed out" });
    });

    if (requestBody) {
      req.write(requestBody);
    }

    req.end();
  });
}

module.exports = { handleApiTool };
