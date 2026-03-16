/**
 * Logger Utility (Node.js)
 */

const fs = require("fs");
const path = require("path");

const LEVELS = { DEBUG: 0, INFO: 1, WARNING: 2, ERROR: 3 };

function setupLogger(logLevel = "INFO") {
  const level = LEVELS[logLevel.toUpperCase()] ?? LEVELS.INFO;
  const logDir = path.join(__dirname, "../../logs");

  if (!fs.existsSync(logDir)) {
    fs.mkdirSync(logDir, { recursive: true });
  }

  const logFile = path.join(logDir, "server.log");

  function write(lvl, msg) {
    if (LEVELS[lvl] < level) return;
    const line = `[${new Date().toISOString()}] [${lvl}] ${msg}`;
    console.log(line);
    fs.appendFileSync(logFile, line + "\n", "utf-8");
  }

  return {
    debug: (msg) => write("DEBUG", msg),
    info: (msg) => write("INFO", msg),
    warning: (msg) => write("WARNING", msg),
    error: (msg) => write("ERROR", msg),
  };
}

module.exports = { setupLogger };
