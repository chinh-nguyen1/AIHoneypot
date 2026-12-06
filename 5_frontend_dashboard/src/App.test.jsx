import React, { act } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import { LANGUAGE_KEY, setLanguage } from "./i18n";
import { fetchDashboardStats, fetchDemoLogs, fetchLiveLogs } from "./services/api";

jest.mock("./services/api");

test("the running dashboard sends API data to the statistics and event views", async () => {
  fetchDashboardStats.mockResolvedValue({
    total_logs: 42,
    attack_counts: {},
    sqli_count: 0,
    xss_count: 7,
    cmdi_count: 0,
    pathtraversal_count: 0,
    unique_ips: 1,
    unclassified_count: 42,
    review_count: 1,
  });
  fetchLiveLogs.mockResolvedValue([{
    id: "4",
    created_at: "2026-11-01T04:00:00",
    client_ip: "192.0.2.10",
    http_method: "GET",
    request_uri: "/search.php",
    attack_type: null,
    confidence_score: null,
    risk_score: null,
    classification_status: "UNCLASSIFIED",
  }, {
    id: "3",
    created_at: "2026-11-01T03:00:00",
    client_ip: "192.0.2.10",
    http_method: "GET",
    request_uri: "/catalog.php",
    attack_type: "SQLi",
    confidence_score: 0.99,
    risk_score: 9,
    classification_status: "CLASSIFIED",
  }]);
  fetchDemoLogs.mockResolvedValue([{ attack_type: "XSS" }, { attack_type: "XSS" }, { attack_type: "SQLi" }]);

  const container = document.createElement("div");
  const root = createRoot(container);
  const previousActEnvironment = globalThis.IS_REACT_ACT_ENVIRONMENT;
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;

  try {
    await act(async () => root.render(<App />));
    expect(container.querySelector(".soc-metric").textContent).toContain("Tổng số sự kiện42");
    expect(container.querySelector("tbody").textContent).toContain("/search.php");
    expect(fetchLiveLogs).toHaveBeenCalledWith("security");
    expect(container.querySelector(".soc-metrics").textContent).toContain("Cần xem xét1");
    expect(container.textContent).not.toContain("CẢNH BÁO TẤN CÔNG NGUY HIỂM");
    expect(container.querySelector('nav a[href="#advisor"]')).toBeNull();
    expect(container.querySelector("#advisor")).toBeNull();
    expect(container.querySelector("nav .soc-chat-launch").textContent).toContain("Trợ lý SOC");
    const xss = Array.from(container.querySelectorAll(".soc-metric")).find((card) => card.textContent.startsWith("Tấn công XSS"));
    expect(xss.querySelector(".soc-demo-count").textContent).toBe("2");
    expect(container.querySelector(".soc-metric--attack-total .soc-demo-count").textContent).toBe("3");
    const callsBeforeLanguageChange = fetchLiveLogs.mock.calls.length;
    await act(async () => {
      const select = container.querySelector(".soc-language-switch select");
      select.value = "en";
      select.dispatchEvent(new Event("change", { bubbles: true }));
    });
    expect(container.querySelector("h1").textContent).toBe("System overview");
    expect(container.querySelector('nav a[href="#events-history"]').textContent).toBe("Security history");
    expect(container.querySelector("#events-title").textContent).toBe("Recent security events");
    expect(container.querySelector("tbody").textContent).toContain("/search.php");
    expect(container.querySelector(".soc-metric").textContent).toContain("Total events42");
    expect(fetchLiveLogs.mock.calls.length).toBe(callsBeforeLanguageChange);
    expect(localStorage.getItem(LANGUAGE_KEY)).toBe("en");
    act(() => setLanguage("vi"));
    expect(container.querySelector("h1").textContent).toBe("Tổng quan hệ thống");
  } finally {
    act(() => root.unmount());
    setLanguage("vi");
    globalThis.IS_REACT_ACT_ENVIRONMENT = previousActEnvironment;
  }
});
