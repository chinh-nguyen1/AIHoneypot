const { execFileSync } = require("node:child_process");
const { copyFileSync, cpSync, existsSync, mkdirSync, renameSync, writeFileSync } = require("node:fs");
const { basename, dirname, join, resolve } = require("node:path");
const { version } = require("./package.json");

if (process.platform !== "win32") {
  throw new Error("Build the Windows package on a Windows machine.");
}

const runtime = dirname(require("electron"));
const outputDirectory = join(__dirname, "dist");
const buildName = `AIHoneypot-SOC-${version}-win-${process.arch}-portable`;
let buildDirectory = join(outputDirectory, buildName);
for (let build = 2; existsSync(buildDirectory); build += 1) {
  buildDirectory = join(outputDirectory, `${buildName}-${build}`);
}
const archive = `${buildDirectory}.zip`;

mkdirSync(outputDirectory, { recursive: true });
mkdirSync(buildDirectory);
cpSync(runtime, buildDirectory, { recursive: true });
renameSync(join(buildDirectory, "electron.exe"), join(buildDirectory, "AIHoneypot SOC Dashboard.exe"));

const appDirectory = join(buildDirectory, "resources", "app");
mkdirSync(appDirectory);
for (const file of ["main.cjs", "start-services.cjs", "connection-config.cjs", "remote-services.cjs", "package.json"]) {
  copyFileSync(join(__dirname, file), join(appDirectory, file));
}
writeFileSync(join(appDirectory, "project-location.json"), JSON.stringify({ projectDirectory: resolve(__dirname, "..") }));
copyFileSync(join(__dirname, "README.md"), join(buildDirectory, "README.md"));
copyFileSync(join(__dirname, "soc-connection.example.json"), join(buildDirectory, "soc-connection.example.json"));

execFileSync(
  "tar.exe",
  ["-a", "-cf", archive, "-C", outputDirectory, basename(buildDirectory)],
  { stdio: "inherit" },
);
console.log(archive);
