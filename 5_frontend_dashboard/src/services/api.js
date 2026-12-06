import axios from "axios";
import { API_BASE_URL } from "./connections";
import { getLanguage } from "../i18n";
const REQUEST_TIMEOUT_MS = 8000;

export class DashboardApiError extends Error {
  constructor(message, { code = "API_ERROR", status = null } = {}) {
    super(message);
    this.name = "DashboardApiError";
    this.code = code;
    this.status = status;
  }
}

function isCount(value) {
  return Number.isSafeInteger(value) && value >= 0;
}

function validateStats(data) {
  const requiredCounts = [
    "total_logs",
    "classified_count",
    "unclassified_count",
    "sqli_count",
    "xss_count",
    "normal_count",
    "unique_ips",
  ];
  if (
    !data ||
    typeof data !== "object" ||
    Array.isArray(data) ||
    requiredCounts.some((field) => !isCount(data[field])) ||
    !data.attack_counts ||
    typeof data.attack_counts !== "object" ||
    Array.isArray(data.attack_counts)
  ) {
    throw new DashboardApiError("API thống kê trả về dữ liệu không hợp lệ.", {
      code: "INVALID_RESPONSE",
    });
  }

  for (const [label, count] of Object.entries(data.attack_counts)) {
    if (!label || !isCount(count)) {
      throw new DashboardApiError(
        "API thống kê có nhãn hoặc số lượng phân loại không hợp lệ.",
        { code: "INVALID_RESPONSE" },
      );
    }
  }
  return data;
}

function isEventId(value) {
  return (
    (typeof value === "string" && value.length > 0) ||
    (Number.isSafeInteger(value) && value > 0)
  );
}

function validateLog(log) {
  if (!log || typeof log !== "object" || Array.isArray(log)) {
    throw new DashboardApiError("API log trả về một sự kiện không hợp lệ.", {
      code: "INVALID_RESPONSE",
    });
  }

  const validNullableClassification =
    (log.attack_type === null || typeof log.attack_type === "string") &&
    (log.confidence_score === null ||
      (typeof log.confidence_score === "number" &&
        Number.isFinite(log.confidence_score) &&
        log.confidence_score >= 0 &&
        log.confidence_score <= 1)) &&
    (log.risk_score === null ||
      (Number.isInteger(log.risk_score) &&
        log.risk_score >= 1 &&
        log.risk_score <= 10));

  if (
    !isEventId(log.id) ||
    typeof log.created_at !== "string" ||
    typeof log.client_ip !== "string" ||
    typeof log.http_method !== "string" ||
    typeof log.request_uri !== "string" ||
    !validNullableClassification ||
    !["CLASSIFIED", "UNCLASSIFIED"].includes(log.classification_status) ||
    (log.classification_status === "UNCLASSIFIED" &&
      (log.attack_type !== null ||
        log.confidence_score !== null ||
        log.risk_score !== null))
  ) {
    throw new DashboardApiError("API log trả về một sự kiện không hợp lệ.", {
      code: "INVALID_RESPONSE",
    });
  }

  if (
    log.recommendation !== undefined &&
    log.recommendation !== null &&
    typeof log.recommendation !== "string"
  ) {
    throw new DashboardApiError(
      "API log trả về khuyến nghị không hợp lệ.",
      { code: "INVALID_RESPONSE" },
    );
  }

  if (log.demo_guidance !== undefined && (
    !Array.isArray(log.demo_guidance) ||
    log.demo_guidance.some((step) => !Array.isArray(step) || step.length !== 2 || step.some((part) => typeof part !== "string"))
  )) {
    throw new DashboardApiError("API log trả về hướng dẫn mô phỏng không hợp lệ.", {
      code: "INVALID_RESPONSE",
    });
  }
}

function validateLogs(data) {
  if (!Array.isArray(data)) {
    throw new DashboardApiError("API log phải trả về một danh sách.", {
      code: "INVALID_RESPONSE",
    });
  }
  data.forEach(validateLog);
  return data;
}

async function get(path, validate) {
  let response;
  try {
    response = await axios.get(`${API_BASE_URL}${path}`, {
      timeout: REQUEST_TIMEOUT_MS,
    });
  } catch (error) {
    const status = error?.response?.status;
    if (status) {
      throw new DashboardApiError(
        `API trả về lỗi HTTP ${status}.`,
        { code: "HTTP_ERROR", status },
      );
    }
    if (error?.code === "ECONNABORTED" || error?.code === "ETIMEDOUT") {
      throw new DashboardApiError("Kết nối API đã hết thời gian chờ.", {
        code: "TIMEOUT",
      });
    }
    throw new DashboardApiError("Không thể kết nối tới AI Engine API.", {
      code: "NETWORK_ERROR",
    });
  }

  if (
    !response ||
    !Number.isInteger(response.status) ||
    response.status < 200 ||
    response.status >= 300
  ) {
    throw new DashboardApiError(
      `API trả về lỗi HTTP ${response?.status ?? "không xác định"}.`,
      { code: "HTTP_ERROR", status: response?.status ?? null },
    );
  }

  let data = response.data;
  if (typeof data === "string") {
    try {
      data = JSON.parse(data);
    } catch {
      throw new DashboardApiError("API không trả về JSON hợp lệ.", {
        code: "INVALID_JSON",
      });
    }
  }
  return validate(data);
}

export const fetchDashboardStats = () => get("/stats", validateStats);
export const fetchPipelineStatus = () => get("/soc/pipeline-status", (data) => data);

export const fetchLiveLogs = (scope = "all") =>
  get(scope === "all" ? "/logs/live" : "/logs/live?scope=" + encodeURIComponent(scope), validateLogs);
export const fetchDemoLogs = () => get("/soc/demo", validateLogs);
export const fetchDemoVariants = () => get("/soc/demo/variants", (data) => data);
export const fetchWebsites = () => get("/soc/websites", (data) => data);
export const fetchWebsiteEvents = (id, kind, before) => {
  const query = new URLSearchParams({ kind });
  if (before !== null) query.set("before", before);
  return get(`/soc/websites/${encodeURIComponent(id)}/events?${query}`, (data) => data);
};

export async function createWebsite(name, host) {
  const { data } = await axios.post(API_BASE_URL + "/soc/websites", { name, host }, { timeout: REQUEST_TIMEOUT_MS });
  return data;
}

export async function renewWebsiteToken(id) {
  const { data } = await axios.post(API_BASE_URL + `/soc/websites/${encodeURIComponent(id)}/token`, null, { timeout: REQUEST_TIMEOUT_MS });
  return data.token;
}

export async function importWebsiteLogs(id, file) {
  const { data } = await axios.post(API_BASE_URL + `/soc/websites/${encodeURIComponent(id)}/import`, file, {
    headers: { "Content-Type": "text/plain" },
    timeout: 60000,
  });
  return data;
}

export const websiteLogEndpoint = (id) => API_BASE_URL + `/soc/websites/${encodeURIComponent(id)}/logs`;

export async function createDemoEvent(scenario, variant) {
  const { data } = await axios.post(API_BASE_URL + "/soc/demo", { scenario, variant }, { timeout: REQUEST_TIMEOUT_MS });
  validateLog(data);
  return data;
}

export async function askGemini(question, eventId, previousQuestions, language = getLanguage()) {
  const { data } = await axios.post(API_BASE_URL + "/soc/chat", {
    question,
    event_id: eventId,
    previous_questions: previousQuestions,
    language,
  }, { timeout: 26000 });
  if (typeof data?.answer !== "string" || !data.answer.trim()) {
    throw new DashboardApiError("Gemini trả về câu trả lời không hợp lệ.");
  }
  return data.answer;
}


export function fetchLogHistory({ before, search, period, status, highRisk, scope }) {
  const query = new URLSearchParams({ q: search, period, status });
  if (before !== null) query.set("before", before);
  if (highRisk) query.set("high_risk", "true");
  if (scope) query.set("scope", scope);
  return get("/logs/history?" + query, (page) => {
    if (!page || (page.next_before !== null && !/^[1-9]\d*$/.test(page.next_before))) {
      throw new DashboardApiError("API trả về con trỏ phân trang không hợp lệ.", {
        code: "INVALID_RESPONSE",
      });
    }
    return { items: validateLogs(page.items), next_before: page.next_before };
  });
}
