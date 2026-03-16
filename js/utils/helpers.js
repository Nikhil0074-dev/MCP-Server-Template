/**
 * Helper Utilities (Node.js)
 */

/**
 * Parse JSON body from an incoming HTTP request.
 * @param {http.IncomingMessage} req
 * @returns {Promise<Object>}
 */
function parseRequestBody(req) {
  return new Promise((resolve, reject) => {
    let raw = "";
    req.on("data", (chunk) => (raw += chunk));
    req.on("end", () => {
      try {
        resolve(JSON.parse(raw));
      } catch {
        reject(new Error("Invalid JSON body"));
      }
    });
    req.on("error", reject);
  });
}

/**
 * Standardized response builder.
 * @param {boolean} success
 * @param {*} data
 * @param {string|null} error
 * @returns {Object}
 */
function buildResponse(success, data = null, error = null) {
  return { success, data, error };
}

/**
 * Validate required fields in tool input.
 * @param {Object} inputData
 * @param {string[]} requiredFields
 * @returns {[boolean, string]}
 */
function validateToolInput(inputData, requiredFields) {
  const missing = requiredFields.filter((f) => !(f in inputData));
  if (missing.length > 0) {
    return [false, `Missing required fields: ${missing.join(", ")}`];
  }
  return [true, ""];
}

module.exports = { parseRequestBody, buildResponse, validateToolInput };
