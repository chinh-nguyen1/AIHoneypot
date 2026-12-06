import React, { act } from "react";
import { createRoot } from "react-dom/client";
import LanguageSwitch from "../components/LanguageSwitch";
import OverviewCards from "../components/OverviewCards";
import EventGuidance from "../components/EventGuidance";
import LiveLogTable from "../components/LiveLogTable";
import { answerSocQuestion } from "../services/socChat";
import { LANGUAGE_KEY, getLanguage, getLocale, setLanguage, translate } from ".";
import messages from "./messages.json";
import demoMessages from "./demoMessages.json";

beforeEach(() => { globalThis.IS_REACT_ACT_ENVIRONMENT = true; setLanguage("vi"); });
afterEach(() => { jest.restoreAllMocks(); setLanguage("vi"); });

test("language changes translate mounted metrics and guidance without altering their evidence", () => {
  const host = document.createElement("div");
  const root = createRoot(host);
  const stats = { total_logs: 42, unique_ips: 7, review_count: 2 };
  const event = { id: "DEMO-007", attack_type: "XSS", classification_status: "CLASSIFIED", demo_variant: "XSS lưu trữ",
    demo_guidance: [["Tìm và cách ly nội dung đã lưu", "Rà soát bình luận, đánh giá hoặc nội dung có thể xuất hiện với nhiều người. Giữ bản sao phục vụ điều tra trước khi ẩn mục đáng ngờ."]] };
  const evidence = JSON.stringify({ stats, event });
  act(() => root.render(<><LanguageSwitch /><OverviewCards stats={stats} demoCounts={{ SQLi: 3, XSS: 4, CmdI: 1, PathTraversal: 2 }} /><EventGuidance event={event} /></>));
  try {
    expect(host.textContent).toContain("Tổng số sự kiện42");
    const select = host.querySelector("select");
    act(() => { select.value = "en"; select.dispatchEvent(new Event("change", { bubbles: true })); });
    expect(host.textContent).toContain("Total events42");
    expect(host.textContent).toContain("Suggested response steps");
    expect(host.textContent).toContain("Locate and quarantine stored content");
    expect(host.textContent).not.toContain("Cách xử lý đề xuất");
    expect(host.querySelector(".soc-metric--attack-total .soc-demo-count").textContent).toBe("10");
    expect(document.documentElement.lang).toBe("en");
    expect(localStorage.getItem(LANGUAGE_KEY)).toBe("en");
    expect(JSON.stringify({ stats, event })).toBe(evidence);
    act(() => setLanguage("vi"));
    expect(host.textContent).toContain("Tổng số sự kiện42");
    expect(host.textContent).toContain("Tìm và cách ly nội dung đã lưu");
  } finally { act(() => root.unmount()); }
});

test("unrelated storage updates and unsupported languages do not change the preference", () => {
  setLanguage("en");
  setLanguage("fr");
  window.dispatchEvent(new StorageEvent("storage", { key: "aihoneypot.soc.bookmarks.v1" }));
  expect(getLanguage()).toBe("en");
  expect(getLocale()).toBe("en-US");
  localStorage.setItem(LANGUAGE_KEY, "vi");
  window.dispatchEvent(new StorageEvent("storage", { key: LANGUAGE_KEY }));
  expect(getLanguage()).toBe("vi");
  expect(getLocale()).toBe("vi-VN");
});

test("storage restrictions still allow switching language for the current session", () => {
  jest.spyOn(Storage.prototype, "setItem").mockImplementation(() => { throw new Error("storage blocked"); });
  expect(() => setLanguage("en")).not.toThrow();
  expect(getLanguage()).toBe("en");
  expect(translate("Đóng")).toBe("Close");
});

test("translation interpolation preserves values and unknown raw evidence", () => {
  setLanguage("en");
  expect(translate("Đã nhập 12 dòng. Bỏ qua 3 dòng sai định dạng.")).toBe("Imported 12 lines. Skipped 3 invalid lines.");
  expect(translate("API trả về lỗi HTTP 503.")).toBe("The API returned HTTP error 503.");
  expect(translate("API log trả về một sự kiện không hợp lệ.")).toBe("The log API returned an invalid event.");
  expect(translate("/search.php?q=test&marker=DEMO-007")).toBe("/search.php?q=test&marker=DEMO-007");
  expect(translate(null)).toBeNull();
  expect(translate(" XSS lưu trữ ")).toBe(" Stored XSS ");
});

test("all catalog translations preserve the same named placeholders", () => {
  const placeholders = (text) => [...text.matchAll(/\{(\w+)\}/g)].map((match) => match[1]).sort();
  for (const [vi, en] of Object.entries({ ...messages, ...demoMessages })) {
    expect(typeof en).toBe("string");
    expect(en.trim().length).toBeGreaterThan(0);
    expect(placeholders(en)).toEqual(placeholders(vi));
  }
});

test("built-in SOC answers support English queries and keep real/demo provenance", () => {
  const data = { stats: { total_logs: 35, unique_ips: 2, unclassified_count: 3 }, logs: [
    { id: "12", attack_type: "SQLi", classification_status: "CLASSIFIED", risk_score: 9 },
    { id: "DEMO-007", attack_type: "XSS", classification_status: "CLASSIFIED", risk_score: 7, demo_variant: "XSS lưu trữ" },
  ] };
  expect(answerSocQuestion("Summarize the overview", data, undefined, "en").text).toContain("35 requests from 2 source IPs");
  expect(answerSocQuestion("High-risk events", data, undefined, "en").text).toContain("1 events with risk");
  expect(answerSocQuestion("Event #12", data, undefined, "en").text).toContain("Event #12 · SQL Injection. Risk score 9/10.");
  expect(answerSocQuestion("Event DEMO-007", data, undefined, "en").text).toContain("Simulated event #DEMO-007 · XSS · Stored XSS");
  expect(answerSocQuestion("How should I respond to XSS?", data, undefined, "en").tips[0]).toContain("Encode output");
});

test("Vietnamese event details explain analysis sources while retaining the source code", () => {
  const host = document.createElement("div");
  const root = createRoot(host);
  const originalShowModal = HTMLDialogElement.prototype.showModal;
  HTMLDialogElement.prototype.showModal = function () { this.open = true; };
  const event = { id: "12", attack_type: "SQLi", classification_status: "CLASSIFIED", risk_score: 9,
    ai_source: "Local_ML", request_uri: "/search.php", created_at: "2026-12-06T09:00:00", confidence_score: 1 };
  const originalEvidence = JSON.stringify(event);
  try {
    act(() => root.render(<LiveLogTable logs={[event]} />));
    act(() => host.querySelector('button[aria-label="Xem chi tiết sự kiện 12"]').click());
    expect(host.querySelector("dialog").textContent).toContain("Phân tích tại máy (Local_ML)");
    act(() => setLanguage("en"));
    expect(host.querySelector("dialog").textContent).toContain("Local analysis (Local_ML)");
    expect(JSON.stringify(event)).toBe(originalEvidence);
  } finally {
    act(() => root.unmount());
    if (originalShowModal) HTMLDialogElement.prototype.showModal = originalShowModal;
    else delete HTMLDialogElement.prototype.showModal;
  }
});
