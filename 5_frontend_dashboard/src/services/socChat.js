import { getEventGuidance } from "./eventGuidance";
import { getLanguage, translate } from "../i18n";

const topics = [
  ["SQLi", "SQL Injection", /\b(sql[ -]?injection|sqli|chen lenh sql)\b/],
  ["XSS", "XSS", /\b(xss|cross site scripting)\b/],
  ["CmdI", "Command Injection", /\b(command[ -]?injection|cmdi|chen lenh he thong)\b/],
  ["PathTraversal", "Path Traversal", /\b(path[ -]?traversal|directory[ -]?traversal|duyet duong dan)\b/],
  ["Normal", "Bình thường"],
];

function normalize(question) {
  return question.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d");
}

export function getQuestionEventId(question) {
  const demoId = question.match(/\bDEMO-[0-9]{3,12}\b/i);
  if (demoId) return demoId[0].toUpperCase();
  return normalize(question).match(/(?:#\s*|\b(?:su kien|event|ma|id)\s*#?\s*)([1-9]\d{0,18})\b/)?.[1] ?? null;
}

export function answerSocQuestion(question, { stats, logs, stale }, previous, language = getLanguage()) {
  const t = (source, values) => translate(source, values, language);
  const tipsFor = (event) => getEventGuidance(event).map(([title, detail]) => t(title) + ". " + t(detail));
  const eventLabel = (event) => event.classification_status !== "CLASSIFIED"
    ? t("Chưa phân loại") : t(topics.find(([id]) => id === event.attack_type)?.[1] ?? "Loại khác");
  const withStale = (text) => stale ? text + " " + t("Dashboard đang mất kết nối, nên đây là dữ liệu từ lần tải trước.") : text;
  const query = normalize(question);
  const eventId = getQuestionEventId(question);
  const event = eventId && logs?.find(({ id }) => String(id) === eventId);

  if (eventId) {
    if (!event) return { text: logs
      ? t("Mã #{id} không có trong danh sách gần nhất. Bạn có thể tìm mã trong Nhật ký → Lịch sử.", { id: eventId })
      : t("Chưa tải được nhật ký gần nhất để tra mã sự kiện.") };
    const risk = event.risk_score === null ? "" : t(" Điểm rủi ro {risk}/10.", { risk: event.risk_score });
    const label = eventId.startsWith("DEMO-") ? t("Sự kiện mô phỏng #") : t("Sự kiện #");
    const variant = event.demo_variant ? " · " + t(event.demo_variant) : "";
    return { text: withStale(label + eventId + " · " + eventLabel(event) + variant + "." + risk), tips: tipsFor(event), topic: event };
  }

  const type = topics.find(([, , pattern]) => pattern?.test(query));
  const topic = type ? { attack_type: type[0], classification_status: "CLASSIFIED" } : previous?.topic;
  if (type || (topic && /^(roi |thi |vay )?(buoc|uu tien|can lam|xu ly|khac phuc|giai quyet|kiem tra)|\b(next step|what next|first step|how to respond|remediat|mitigat)/.test(query))) {
    return { text: t("Các bước xử lý cho {label}, theo thứ tự đề xuất.", { label: eventLabel(topic) }), tips: tipsFor(topic), topic };
  }
  if (/\b(rui ro cao|uu tien|nguy hiem nhat|high[ -]risk|priority|most dangerous)\b/.test(query)) {
    if (!logs) return { text: t("Chưa tải được nhật ký gần nhất để đếm sự kiện rủi ro cao.") };
    const risky = logs.filter(({ risk_score }) => risk_score >= 8).sort((a, b) => b.risk_score - a.risk_score);
    const items = risky.slice(0, 5).map((item) => "#" + item.id + " · " + eventLabel(item) + " · " + item.risk_score + "/10");
    return { text: withStale(t("Có {count} sự kiện rủi ro từ 8/10 trong {total} sự kiện gần nhất.", { count: risky.length, total: logs.length })), items };
  }
  if (/\b(chua phan loai|unclassified)\b/.test(query)) {
    const unclassified = { classification_status: "UNCLASSIFIED" };
    return { text: stats
      ? withStale(t("Hiện có {count} sự kiện chưa phân loại. Hãy xác minh trước khi kết luận.", { count: stats.unclassified_count }))
      : t("Hãy xác minh sự kiện trước khi kết luận."), tips: tipsFor(unclassified), topic: unclassified };
  }
  if (/\b(tong quan|tong so|thong ke|bao nhieu su kien|tom tat|overview|total|statistics|how many|summari[sz]e|summary)\b/.test(query)) {
    const reviewCount = stats?.review_count;
    return { text: stats
      ? withStale(t("Dashboard ghi nhận {total} yêu cầu từ {ips} IP nguồn. ", { total: stats.total_logs, ips: stats.unique_ips }) +
        (reviewCount == null
          ? t("Có {count} sự kiện chưa phân loại.", { count: stats.unclassified_count })
          : t("Có {count} sự kiện cần xem xét.", { count: reviewCount })))
      : t("Chưa tải được thống kê. Bạn có thể bấm Làm mới ở Tổng quan rồi hỏi lại.") };
  }
  return { text: t("Mình hỗ trợ xem tổng quan, tìm sự kiện gần nhất theo mã và gợi ý cách xử lý SQL Injection, XSS, Command Injection hoặc Path Traversal. Bạn có thể hỏi “Xử lý XSS thế nào?” hoặc nhập mã, ví dụ “Sự kiện #12”.") };
}
