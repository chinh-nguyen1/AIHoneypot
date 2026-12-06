const { app, BrowserWindow, Menu, dialog, shell } = require("electron");
const { startServices } = require("./start-services.cjs");
const { dirname } = require("node:path");
const { loadConnectionConfig } = require("./connection-config.cjs");
const { startRemoteServices, stopRemoteServices } = require("./remote-services.cjs");

const dashboard = new URL("http://localhost:3000/#overview");
const simulation = new URL("http://localhost:8081/");
let techStore = new URL("http://localhost:8083/");
let connectionMode = "local";
const appOrigins = new Set([dashboard.origin, simulation.origin]);
let window;
let displayedPage = dashboard;
let startup;
let servicesReady = false;

app.setName("AIHoneypot SOC Dashboard");

function showStartup(message, failed = false) {
  if (window.isDestroyed()) return;
  const safeMessage = message.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
  const html = `<!doctype html><html lang="vi"><meta charset="utf-8">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
    <title>AIHoneypot SOC Dashboard</title>
    <style>
      body { margin: 0; min-height: 100vh; display: grid; place-items: center; background: #0b1220; color: #edf4f7; font: 16px/1.6 system-ui, sans-serif; }
      main { width: min(460px, 80vw); padding: 2rem; border: 1px solid #304656; border-radius: 20px; background: #142131; }
      h1 { margin: 0; font-size: 1.6rem; }
      p { margin: .6rem 0; color: #c3d6dd; }
      small { color: #a3eccd; }
    </style>
    <main><h1>AIHoneypot SOC Dashboard</h1><p role="status">${safeMessage}</p>
    ${failed ? "<small>Nhấn Ctrl+R để thử lại.</small>" : ""}</main></html>`;
  window.loadURL("data:text/html;charset=utf-8," + encodeURIComponent(html)).catch(() => {});
}

function openApp(page) {
  displayedPage = page;
  if (startup) return;
  servicesReady = false;
  showStartup("Đang chuẩn bị hệ thống…");
  startup = Promise.resolve().then(async () => {
    const config = loadConnectionConfig(app.getAppPath(), dirname(app.getPath("exe")));
    techStore = new URL(config.decoyUrl);
    connectionMode = config.mode;
    window.setTitle("AIHoneypot SOC Dashboard · " + config.label);
    if (config.mode === "ssh") return startRemoteServices(config, showStartup);
    await stopRemoteServices();
    return startServices(app.getAppPath(), showStartup);
  })
    .then(() => {
      servicesReady = true;
      if (!window.isDestroyed()) openPage(displayedPage);
    })
    .catch((error) => showStartup(error.message, true))
    .finally(() => { startup = undefined; });
}

function openPage(page) {
  displayedPage = page;
  if (!servicesReady) return openApp(page);
  window.loadURL(page.href, { extraHeaders: "Cache-Control: no-cache\n" }).catch((error) => {
    // Switching pages while a load is in progress cancels the old request.
    if (error.code !== "ERR_ABORTED" && displayedPage === page && !window.isDestroyed()) {
      dialog.showMessageBox(window, {
        type: "warning",
        title: "AIHoneypot SOC Dashboard",
        message: "Không kết nối được tới dịch vụ SOC đã chọn.",
        buttons: ["Đóng"],
        detail: connectionMode === "ssh" ? "Nhấn Ctrl+R để app kết nối lại SSH." : "Nhấn Ctrl+R để app kiểm tra Docker và thử lại.",
      });
    }
  });
}

function allowLocalNavigation(event) {
  const url = new URL(event.url);
  if (appOrigins.has(url.origin)) return;
  event.preventDefault();
  if (url.origin === techStore.origin) shell.openExternal(url.href);
}

function createWindow() {
  window = new BrowserWindow({
    title: "AIHoneypot SOC Dashboard",
    width: 1440,
    height: 960,
    minWidth: 720,
    minHeight: 540,
    backgroundColor: "#0b1220",
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webviewTag: false,
    },
  });

  const contents = window.webContents;
  contents.session.setPermissionCheckHandler(() => false);
  contents.session.setPermissionRequestHandler((_contents, _permission, respond) => respond(false));
  contents.on("will-navigate", allowLocalNavigation);
  contents.on("will-redirect", (event) => {
    if (!appOrigins.has(new URL(event.url).origin)) event.preventDefault();
  });
  contents.on("did-navigate", (_event, destination) => {
    const url = new URL(destination);
    if (appOrigins.has(url.origin)) displayedPage = url;
  });
  contents.on("did-navigate-in-page", (_event, destination, isMainFrame) => {
    if (isMainFrame) displayedPage = new URL(destination);
  });
  contents.setWindowOpenHandler(({ url }) => {
    const destination = new URL(url);
    if (appOrigins.has(destination.origin)) openPage(destination);
    if (destination.origin === techStore.origin) shell.openExternal(destination.href);
    return { action: "deny" };
  });

  Menu.setApplicationMenu(Menu.buildFromTemplate([
    {
      label: "AIHoneypot",
      submenu: [
        { label: "Tổng quan", accelerator: "Ctrl+1", click: () => openPage(dashboard) },
        { label: "Mô phỏng sự kiện SOC", accelerator: "Ctrl+2", click: () => openPage(simulation) },
        { label: "Mở TechStore", click: () => {
          if (servicesReady) shell.openExternal(techStore.href);
        } },
        { type: "separator" },
        { label: "Tải lại", accelerator: "Ctrl+R", click: () => openApp(displayedPage) },
        { label: "Thoát", role: "quit" },
      ],
    },
  ]));
  openApp(dashboard);
}

if (app.requestSingleInstanceLock()) {
  app.on("second-instance", () => {
    if (!window || window.isDestroyed()) return;
    if (window.isMinimized()) window.restore();
    window.focus();
  });
  app.on("before-quit", () => { stopRemoteServices().catch(() => {}); });
  app.on("window-all-closed", () => app.quit());
  app.whenReady().then(createWindow);
} else {
  app.quit();
}
