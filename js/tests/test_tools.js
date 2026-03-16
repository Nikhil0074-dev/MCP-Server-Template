/**
 * Test Suite for MCP Server Tools (Node.js)
 * Run with: node --test js/tests/test_tools.js
 */

const assert = require("assert");
const { test } = require("node:test");

// Patch http module for tests
const originalHttps = require("https");

const { handleApiTool } = require("../tools/apiTool");
const { buildResponse, validateToolInput } = require("../utils/helpers");

test("handleApiTool - missing URL returns 400", async () => {
  const result = await handleApiTool({});
  assert.strictEqual(result.status_code, 400);
  assert.ok(result.error.includes("url"));
});

test("handleApiTool - invalid URL returns 400", async () => {
  const result = await handleApiTool({ url: "not-a-url" });
  assert.strictEqual(result.status_code, 400);
  assert.ok(result.error.includes("Invalid URL"));
});

test("buildResponse - success", () => {
  const resp = buildResponse(true, { key: "value" });
  assert.strictEqual(resp.success, true);
  assert.deepStrictEqual(resp.data, { key: "value" });
  assert.strictEqual(resp.error, null);
});

test("buildResponse - failure", () => {
  const resp = buildResponse(false, null, "Something went wrong");
  assert.strictEqual(resp.success, false);
  assert.strictEqual(resp.error, "Something went wrong");
});

test("validateToolInput - valid input", () => {
  const [isValid, msg] = validateToolInput({ url: "http://x.com" }, ["url"]);
  assert.strictEqual(isValid, true);
});

test("validateToolInput - missing field", () => {
  const [isValid, msg] = validateToolInput({}, ["url"]);
  assert.strictEqual(isValid, false);
  assert.ok(msg.includes("url"));
});
