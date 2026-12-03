const { existsSync, readFileSync } = require("node:fs");
const { join } = require("node:path");

function validateConnection(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)
      || !["local", "ssh"].includes(value.mode)) {
    throw new Error("soc-connection.json phải chọn mode là local hoặc ssh.");
  }
  const label = value.label || (value.mode === "ssh" ? "Máy chủ qua SSH" : "Môi trường local");
  if (typeof label !== "string" || label.length > 80 || /[\r\n]/.test(label)) {
    throw new Error("Tên môi trường SOC không hợp lệ.");
  }
  if (value.mode === "ssh" && (typeof value.sshHost !== "string"
      || !/^[a-zA-Z0-9][a-zA-Z0-9._-]{0,252}$/.test(value.sshHost))) {
    throw new Error("sshHost phải là tên máy chủ hoặc Host alias trong cấu hình OpenSSH, không chứa mật khẩu.");
  }
  let decoy;
  try { decoy = new URL(value.decoyUrl || "http://localhost:8083/"); } catch {
    throw new Error("decoyUrl trong soc-connection.json không hợp lệ.");
  }
  if (!["http:", "https:"].includes(decoy.protocol) || decoy.username || decoy.password) {
    throw new Error("decoyUrl phải dùng HTTP hoặc HTTPS và không chứa thông tin đăng nhập.");
  }
  return { mode: value.mode, label, sshHost: value.sshHost, decoyUrl: decoy.href };
}

function loadConnectionConfig(appDirectory, executableDirectory) {
  const candidates = [...new Set([executableDirectory, appDirectory])]
    .filter(Boolean).map((directory) => join(directory, "soc-connection.json"));
  const location = candidates.find((file) => existsSync(file));
  if (!location) return validateConnection({ mode: "local" });
  let value;
  try { value = JSON.parse(readFileSync(location, "utf8").replace(/^\uFEFF/, "")); } catch {
    throw new Error("Không đọc được soc-connection.json. Kiểm tra tệp JSON bên cạnh app rồi nhấn Ctrl+R.");
  }
  return validateConnection(value);
}

module.exports = { loadConnectionConfig, validateConnection };
