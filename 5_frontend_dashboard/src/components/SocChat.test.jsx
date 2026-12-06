import React, { act } from "react";
import { createRoot } from "react-dom/client";
import SocChat from "./SocChat";
import { askGemini } from "../services/api";
import { setLanguage } from "../i18n";

jest.mock("../services/api", () => ({ askGemini: jest.fn() }));

const event = {
  id: "215", classification_status: "CLASSIFIED", attack_type: "SQLi",
  risk_score: 9, ai_source: "Local_ML", event_kind: "ATTACK",
};
let host;
let root;
let originalShowModal;
let previousActEnvironment;

beforeEach(() => {
  previousActEnvironment = globalThis.IS_REACT_ACT_ENVIRONMENT;
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  setLanguage("vi");
  askGemini.mockReset();
  originalShowModal = HTMLDialogElement.prototype.showModal;
  HTMLDialogElement.prototype.showModal = function () { this.open = true; };
  host = document.createElement("div");
  document.body.appendChild(host);
  root = createRoot(host);
});

afterEach(() => {
  act(() => root.unmount());
  host.remove();
  if (originalShowModal) HTMLDialogElement.prototype.showModal = originalShowModal;
  else delete HTMLDialogElement.prototype.showModal;
  setLanguage("vi");
  globalThis.IS_REACT_ACT_ENVIRONMENT = previousActEnvironment;
});

function mount(language = "vi") {
  setLanguage(language);
  act(() => root.render(<SocChat open event={event} logs={[event]} onClose={jest.fn()} onSelectEvent={jest.fn()} />));
}

async function askSuggestedQuestion() {
  const button = host.querySelector(".soc-chat-suggestions button");
  await act(async () => { button.click(); });
}

test.each([
  ["vi", "Dịch vụ Gemini đang tạm thời quá tải.", "Hướng dẫn có sẵn"],
  ["en", "Gemini is temporarily overloaded.", "Built-in guidance"],
])("provider overload shows a specific %s notice and clearly labels offline event guidance", async (language, notice, source) => {
  const evidence = JSON.stringify(event);
  askGemini.mockRejectedValue({ response: { status: 503, data: { detail: "GEMINI_BUSY" } } });
  mount(language);
  await askSuggestedQuestion();
  expect(host.querySelector(".soc-chat-notice").textContent).toContain(notice);
  expect(host.querySelector(".soc-chat-source").textContent).toBe(source + " · #215");
  expect(host.querySelectorAll(".soc-chat-answer ol li")).toHaveLength(3);
  expect(host.querySelector(".soc-chat-answer-text").textContent).toContain("9/10");
  expect(host.querySelector(".soc-chat-suggestions button").disabled).toBe(false);
  expect(JSON.stringify(event)).toBe(evidence);
});

test("an unavailable SOC API is distinguished from an unavailable Gemini provider without exposing raw errors", async () => {
  askGemini.mockRejectedValue({ code: "ERR_NETWORK", request: {}, message: "PRIVATE_NETWORK_DIAGNOSTIC" });
  mount();
  await askSuggestedQuestion();
  expect(host.querySelector(".soc-chat-notice").textContent).toContain("Không kết nối được tới API SOC.");
  expect(host.textContent).not.toContain("PRIVATE_NETWORK_DIAGNOSTIC");
  expect(host.querySelector(".soc-chat-notice").textContent).not.toContain("Gemini");
  act(() => setLanguage("en"));
  expect(host.querySelector(".soc-chat-notice").textContent).toContain("The dashboard could not connect to the SOC API.");
  expect(host.querySelector(".soc-chat-source").textContent).toBe("Built-in guidance · #215");
});

test.each([
  ["GEMINI_NETWORK_ERROR", "Máy chủ SOC không kết nối được tới dịch vụ Gemini."],
  ["GEMINI_OUTPUT_LIMIT", "đạt giới hạn sinh nội dung"],
  ["GEMINI_BLOCKED", "bộ lọc nội dung"],
  ["GEMINI_EMPTY_RESPONSE", "đã phản hồi nhưng chưa có nội dung trả lời"],
])("%s displays its distinct cause while retaining fallback provenance", async (code, explanation) => {
  askGemini.mockRejectedValue({ response: { status: 502, data: { detail: code } } });
  mount();
  await askSuggestedQuestion();
  expect(host.querySelector(".soc-chat-notice").textContent).toContain(explanation);
  expect(host.querySelector(".soc-chat-source").textContent).toBe("Hướng dẫn có sẵn · #215");
});

test.each([
  [{ code: "ECONNABORTED", message: "PRIVATE_TIMEOUT" }, "API SOC trong thời gian chờ"],
  [{ name: "DashboardApiError", message: "PRIVATE_INVALID_BODY" }, "API SOC trả về câu trả lời không hợp lệ"],
  [{ response: { status: 500, data: { detail: "PRIVATE_SERVER_EXCEPTION" } } }, "API SOC chưa xử lý được câu hỏi"],
])("API timeout, invalid answer and server failures never use raw diagnostic text", async (failure, explanation) => {
  askGemini.mockRejectedValue(failure);
  mount();
  await askSuggestedQuestion();
  expect(host.querySelector(".soc-chat-notice").textContent).toContain(explanation);
  expect(host.textContent).not.toContain("PRIVATE_");
});

test("a subsequent successful Gemini answer keeps earlier fallback history and event context intact", async () => {
  askGemini.mockRejectedValueOnce({ response: { status: 503, data: { detail: "GEMINI_BUSY" } } })
    .mockResolvedValueOnce("Sự kiện #215 cần xác minh trước khi kết luận.");
  mount();
  await askSuggestedQuestion();
  await askSuggestedQuestion();
  const sources = [...host.querySelectorAll(".soc-chat-source")].map(node => node.textContent);
  expect(sources).toEqual(["Hướng dẫn có sẵn · #215", "Gemini · #215"]);
  expect(host.querySelectorAll(".soc-chat-notice")).toHaveLength(1);
  expect(host.querySelectorAll(".soc-chat-question")).toHaveLength(2);
  expect(host.textContent).toContain("Sự kiện #215 cần xác minh trước khi kết luận.");
  expect(askGemini.mock.calls[1][1]).toBe("215");
  expect(askGemini.mock.calls[1][2]).toEqual(["Tóm tắt sự kiện này"]);
});
