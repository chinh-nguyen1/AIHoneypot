const assert = require("node:assert/strict");
const { createServer } = require("node:net");
const { test } = require("node:test");
const { validateConnection, loadConnectionConfig } = require("./connection-config.cjs");
const { tunnelArguments, assertPortsFree, remoteReady } = require("./remote-services.cjs");

test("a missing connection file retains local startup", () => {
  const config = loadConnectionConfig();
  assert.equal(config.mode, "local");
  assert.equal(config.decoyUrl, "http://localhost:8083/");
});

test("remote mode accepts a named SSH host and a public HTTPS decoy", () => {
  const config = validateConnection({ mode: "ssh", sshHost: "capstone-vps", decoyUrl: "https://trap.example.test" });
  assert.equal(config.sshHost, "capstone-vps");
  assert.equal(config.decoyUrl, "https://trap.example.test/");
});

test("invalid SSH configuration fails instead of falling back to local", () => {
  for (const sshHost of [undefined, "-oProxyCommand=bad", "user@server", "host name"]) {
    assert.throws(() => validateConnection({ mode: "ssh", sshHost }));
  }
  assert.throws(() => validateConnection({ mode: "unknown" }));
});

test("the external web link rejects script URLs and embedded credentials", () => {
  for (const decoyUrl of ["javascript:alert(1)", "file:///tmp/index.html", "https://user:secret@trap.example.test"]) {
    assert.throws(() => validateConnection({ mode: "local", decoyUrl }));
  }
});

test("SSH forwards only loopback ports and verifies the server identity", () => {
  const args = tunnelArguments("capstone-vps");
  const forwards = args.flatMap((value, index) => value === "-L" ? [args[index + 1]] : []);
  assert.deepEqual(forwards, [3000, 8000, 8081, 8083].map((port) => `127.0.0.1:${port}:127.0.0.1:${port}`));
  assert.ok(args.includes("StrictHostKeyChecking=yes"));
  assert.ok(args.includes("ExitOnForwardFailure=yes"));
  assert.ok(args.includes("BatchMode=yes"));
  assert.equal(args.at(-1), "capstone-vps");
});

test("occupied local ports are reported before a remote connection is attempted", async () => {
  const server = createServer();
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const port = server.address().port;
  try { await assert.rejects(assertPortsFree([port]), /đang được dùng/); }
  finally { await new Promise((resolve) => server.close(resolve)); }
  await assertPortsFree([port]);
});

test("remote startup requires both a valid API and the dashboard pages", async () => {
  const request = async (url) => ({
    ok: true,
    text: async () => "AI-WebHoneypot SOC Dashboard",
    json: async () => ({ total_logs: 12 }),
  });
  assert.equal(await remoteReady(request), true);
  assert.equal(await remoteReady(async () => ({ ok: false })), false);
  assert.equal(await remoteReady(async () => { throw new Error("SSH unavailable"); }), false);
  assert.equal(await remoteReady(async () => ({ ...await request(), json: async () => ({ unrelated: true }) })), false);
});
