// These addresses belong to the browser/desktop client. Docker services use
// their own internal names; changing the public TechStore URL does not move logs.
function httpUrl(value, fallback) {
  const parsed = new URL(value || fallback);
  if (!["http:", "https:"].includes(parsed.protocol) || parsed.username || parsed.password) {
    throw new Error("Địa chỉ dịch vụ SOC phải dùng HTTP hoặc HTTPS và không chứa mật khẩu.");
  }
  return parsed.href;
}

export const API_BASE_URL = httpUrl(
  process.env.REACT_APP_API_BASE_URL, "http://localhost:8000",
).replace(/\/+$/, "");
export const DASHBOARD_URL = httpUrl(
  process.env.REACT_APP_DASHBOARD_URL, "http://localhost:3000/",
);
export const SIMULATION_URL = httpUrl(
  process.env.REACT_APP_SIMULATION_URL, "http://localhost:8081/",
);
export const DECOY_URL = httpUrl(
  process.env.REACT_APP_DECOY_URL, "http://localhost:8083/",
);
export const ENVIRONMENT_LABEL = process.env.REACT_APP_ENVIRONMENT_LABEL || "Môi trường local";

export function dashboardSection(section) {
  const url = new URL(DASHBOARD_URL);
  url.hash = section;
  return url.href;
}
