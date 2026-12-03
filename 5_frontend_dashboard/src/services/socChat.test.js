import { answerSocQuestion } from "./socChat";

const data = {
  stats: { total_logs: 35, unique_ips: 2, unclassified_count: 33 },
  logs: [
    { id: "12", attack_type: "SQLi", classification_status: "CLASSIFIED", risk_score: 9 },
    { id: "11", attack_type: null, classification_status: "UNCLASSIFIED", risk_score: null },
  ],
};

test("looks up a recent event and reuses its guidance in a follow-up", () => {
  const answer = answerSocQuestion("Xem sự kiện #12", data);
  expect(answer.text).toContain("SQL Injection. Điểm rủi ro 9/10.");
  expect(answer.tips).toHaveLength(3);
  expect(answerSocQuestion("Vậy bước đầu làm gì?", data, answer).tips).toEqual(answer.tips);
  expect(answerSocQuestion("Sự kiện #11", data).text).not.toContain("Điểm rủi ro");
  expect(answerSocQuestion("Sự kiện #99", data).text).toContain("Lịch sử");
});

test("uses available statistics and marks a stale risk list", () => {
  expect(answerSocQuestion("Tóm tắt tổng quan", data).text).toContain("35 yêu cầu");
  const answer = answerSocQuestion("Sự kiện rủi ro cao", { ...data, stale: true });
  expect(answer.text).toContain("dữ liệu từ lần tải trước");
  expect(answer.items).toEqual(["#12 · SQL Injection · 9/10"]);
});
