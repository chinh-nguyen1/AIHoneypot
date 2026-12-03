const { execFile } = require("node:child_process");
const { existsSync, readFileSync } = require("node:fs");
const { dirname, isAbsolute, join } = require("node:path");
const { setTimeout: delay } = require("node:timers/promises");
const { promisify } = require("node:util");

const run = promisify(execFile);
const baseCompose = "docker-compose.yml";
const demoCompose = "compose.demo.yml";
const localCompose = "compose.local.yml";
const services = ["database", "decoy_web", "ai_engine", "log_pipeline", "frontend_dashboard"];
const linuxContext = ["--context", "desktop-linux"];

function findProject(appDirectory) {
  function hasProjectFiles(directory) {
    return existsSync(join(directory, baseCompose))
      && [demoCompose, localCompose].some((file) => existsSync(join(directory, file)));
  }

  let directory = appDirectory;
  while (true) {
    if (hasProjectFiles(directory)) return directory;
    const parent = dirname(directory);
    if (parent === directory) break;
    directory = parent;
  }

  const locationFile = join(appDirectory, "project-location.json");
  if (existsSync(locationFile)) {
    const { projectDirectory } = JSON.parse(readFileSync(locationFile, "utf8"));
    if (typeof projectDirectory === "string" && isAbsolute(projectDirectory) && hasProjectFiles(projectDirectory)) {
      return projectDirectory;
    }
  }
  throw new Error("Không tìm thấy cấu hình Docker của AIHoneypot. Hãy giải nén app bên trong thư mục đồ án.");
}

async function untilReady(check, timeout, message) {
  const deadline = Date.now() + timeout;
  while (Date.now() < deadline) {
    if (await check()) return;
    await delay(1500);
  }
  throw new Error(message);
}

async function endpointReady(port, path, validate) {
  try {
    const response = await fetch(`http://127.0.0.1:${port}${path}`, {
      redirect: "error",
      signal: AbortSignal.timeout(3000),
    });
    if (!response.ok) {
      await response.body?.cancel();
      return false;
    }
    return await validate(response);
  } catch {
    return false;
  }
}

async function startServices(appDirectory, onStatus) {
  const cwd = findProject(appDirectory);
  const composeFiles = [baseCompose, demoCompose, localCompose].filter((file) => existsSync(join(cwd, file)));
  if (!existsSync(join(cwd, ".env"))) {
    throw new Error("Thiếu file .env trong thư mục AIHoneypot. Hãy dùng file cấu hình Docker của đồ án.");
  }
  const desktopCli = join(process.env.ProgramFiles ?? "C:\\Program Files", "Docker", "Docker", "resources", "bin", "docker.exe");
  const docker = existsSync(desktopCli) ? desktopCli : "docker.exe";
  const command = (args, timeout) => run(docker, args, { cwd, timeout, windowsHide: true });

  onStatus("Đang kiểm tra Docker Desktop…");
  try {
    await command(["--version"], 5000);
  } catch {
    throw new Error("Không tìm thấy Docker CLI. Hãy kiểm tra Docker Desktop đã được cài trên máy.");
  }
  const engineReady = async () => {
    try {
      const { stdout } = await command([...linuxContext, "info", "--format", "{{.OSType}}"], 5000);
      return stdout.trim() === "linux";
    } catch {
      return false;
    }
  };
  if (!(await engineReady())) {
    onStatus("Đang mở Docker Desktop…");
    try {
      await command(["desktop", "start", "--detach"], 15000);
    } catch {
      throw new Error("Không mở được Docker Desktop. Hãy mở Docker Desktop để xem thông báo rồi thử lại trong app.");
    }
    await untilReady(engineReady, 120000, "Docker chưa sẵn sàng sau hai phút. Kiểm tra Docker Desktop đang dùng Linux containers rồi thử lại.");
  }

  onStatus("Đang bật các dịch vụ AIHoneypot…");
  try {
    await command([
      ...linuxContext, "compose", "--project-directory", cwd, "--env-file", ".env",
      ...composeFiles.flatMap((file) => ["-f", file]),
      "up", "--detach", "--no-recreate", "--no-deps", "--wait", "--wait-timeout", "90", ...services,
    ], 600000);
  } catch {
    throw new Error("Docker chưa khởi động được các dịch vụ AIHoneypot. Kiểm tra nhóm AIHoneypot trong Docker Desktop và cấu hình .env rồi thử lại.");
  }

  onStatus("Đang đợi Dashboard và AI Engine phản hồi…");
  await untilReady(async () => {
    const results = await Promise.all([
      endpointReady(3000, "/", async (res) => (await res.text()).includes("AI-WebHoneypot SOC Dashboard")),
      endpointReady(8000, "/stats", async (res) => Number.isSafeInteger((await res.json()).total_logs)),
      endpointReady(8081, "/", async (res) => (await res.text()).includes("AI-WebHoneypot SOC Dashboard")),
      endpointReady(8083, "/", async (res) => (await res.text()).includes("TechStore")),
    ]);
    return results.every(Boolean);
  }, 90000, "Docker đã bật nhưng một dịch vụ SOC chưa phản hồi. Hãy kiểm tra các cổng 3000, 8000, 8081 và 8083 rồi thử lại.");
}

module.exports = { startServices };
