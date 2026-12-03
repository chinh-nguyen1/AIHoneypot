const { spawn } = require("node:child_process");
const { createServer } = require("node:net");
const { setTimeout: delay } = require("node:timers/promises");

const FORWARDED_PORTS = [3000, 8000, 8081, 8083];
let tunnel;

function tunnelArguments(sshHost) {
  return [
    "-N", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
    "-o", "ExitOnForwardFailure=yes", "-o", "ConnectTimeout=10",
    "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=3",
    ...FORWARDED_PORTS.flatMap((port) => ["-L", `127.0.0.1:${port}:127.0.0.1:${port}`]),
    sshHost,
  ];
}

async function assertPortsFree(ports = FORWARDED_PORTS) {
  // Fail before opening the app so a running local stack cannot masquerade as
  // the remote machine. ssh also checks its binds with ExitOnForwardFailure.
  for (const port of ports) {
    await new Promise((resolve, reject) => {
      const probe = createServer();
      probe.once("error", () => reject(new Error(
        `Cổng ${port} đang được dùng. Dừng nhóm Docker SOC local hoặc đường hầm cũ trước khi kết nối máy chủ.`,
      )));
      probe.listen({ host: "127.0.0.1", port, exclusive: true }, () => probe.close(resolve));
    });
  }
}

async function stopRemoteServices() {
  const current = tunnel;
  if (!current) return;
  tunnel = undefined;
  if (current.exitCode !== null || current.signalCode !== null) return;
  await new Promise((resolve) => {
    const finish = () => { clearTimeout(timer); resolve(); };
    const timer = setTimeout(finish, 1000);
    current.once("close", finish);
    if (!current.kill()) finish();
  });
}

async function remoteReady(request = fetch) {
  try {
    const results = await Promise.all([
      request("http://127.0.0.1:3000/", { redirect: "error", signal: AbortSignal.timeout(3000) })
        .then(async (response) => response.ok && (await response.text()).includes("AI-WebHoneypot SOC Dashboard")),
      request("http://127.0.0.1:8000/stats", { redirect: "error", signal: AbortSignal.timeout(3000) })
        .then(async (response) => response.ok && Number.isSafeInteger((await response.json()).total_logs)),
      request("http://127.0.0.1:8081/", { redirect: "error", signal: AbortSignal.timeout(3000) })
        .then(async (response) => response.ok && (await response.text()).includes("AI-WebHoneypot SOC Dashboard")),
    ]);
    return results.every(Boolean);
  } catch { return false; }
}

async function startRemoteServices(config, onStatus) {
  await stopRemoteServices();
  await assertPortsFree();
  onStatus(`Đang kết nối ${config.label} qua SSH…`);
  const current = spawn(process.platform === "win32" ? "ssh.exe" : "ssh", tunnelArguments(config.sshHost), {
    windowsHide: true, stdio: ["ignore", "ignore", "pipe"],
  });
  tunnel = current;
  // Drain stderr without echoing local SSH configuration or credentials.
  current.stderr.resume();
  let failed = false;
  current.once("error", () => { failed = true; });
  current.once("exit", () => { failed = true; });
  const deadline = Date.now() + 30000;
  while (!failed && Date.now() < deadline) {
    if (await remoteReady()) {
      if (!failed) return;
      break;
    }
    await delay(1000);
  }
  await stopRemoteServices();
  throw new Error(
    "Chưa kết nối được máy chủ SOC. Kiểm tra OpenSSH, khóa SSH, known_hosts và các dịch vụ trên máy chủ. "
    + "Thử ssh với Host alias đã cấu hình trong PowerShell, rồi nhấn Ctrl+R. App không chuyển sang Docker local khi SSH lỗi.",
  );
}

module.exports = { startRemoteServices, stopRemoteServices, tunnelArguments, assertPortsFree, remoteReady };
