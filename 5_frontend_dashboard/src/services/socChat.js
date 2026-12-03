import { getEventGuidance } from "./eventGuidance";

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

function tipsFor(event) {
  return getEventGuidance(event).map(([title, detail]) => title + ". " + detail);
}

function eventLabel(event) {
  if (event.classification_status !== "CLASSIFIED") return "Chưa phân loại";
  return topics.find(([id]) => id === event.attack_type)?.[1] ?? "Loại khác";
}

function withStale(text, stale) {
  return stale ? text + " Dashboard đang mất kết nối, nên đây là dữ liệu từ lần tải trước." : text;
}

export function answerSocQuestion(question, { stats, logs, stale }, previous) {
  const query = normalize(question);
  const eventId = getQuestionEventId(question);
  const event = eventId && logs?.find(({ id }) => String(id) === eventId);

  if (eventId) {
    if (!event) {
      return { text: logs
        ? "Mã #" + eventId + " không có trong danh sách gần nhất. Bạn có thể tìm mã trong Nhật ký → Lịch sử."
        : "Chưa tải được nhật ký gần nhất để tra mã sự kiện." };
    }
    const risk = event.risk_score === null ? "" : " Điểm rủi ro " + event.risk_score + "/10.";
    const label = eventId.startsWith("DEMO-") ? "Sự kiện mô phỏng #" : "Sự kiện #";
    const variant = event.demo_variant ? " · " + event.demo_variant : "";
    return { text: withStale(label + eventId + " · " + eventLabel(event) + variant + "." + risk, stale), tips: tipsFor(event), topic: event };
  }

  const type = topics.find(([, , pattern]) => pattern?.test(query));
  const topic = type
    ? { attack_type: type[0], classification_status: "CLASSIFIED" }
    : previous?.topic;

  if (type || (topic && /^(roi |thi |vay )?(buoc|uu tien|can lam|xu ly|khac phuc|giai quyet|kiem tra)/.test(query))) {
    return { text: "Các bước xử lý cho " + eventLabel(topic) + ", theo thứ tự đề xuất.", tips: tipsFor(topic), topic };
  }

  if (/\b(rui ro cao|uu tien|nguy hiem nhat)\b/.test(query)) {
    if (!logs) return { text: "Chưa tải được nhật ký gần nhất để đếm sự kiện rủi ro cao." };
    const risky = logs.filter(({ risk_score }) => risk_score >= 8).sort((a, b) => b.risk_score - a.risk_score);
    const items = risky.slice(0, 5).map((item) => "#" + item.id + " · " + eventLabel(item) + " · " + item.risk_score + "/10");
    return { text: withStale("Có " + risky.length + " sự kiện rủi ro từ 8/10 trong " + logs.length + " sự kiện gần nhất.", stale), items };
  }

  if (/\b(chua phan loai|unclassified)\b/.test(query)) {
    const unclassified = { classification_status: "UNCLASSIFIED" };
    return { text: stats
      ? withStale("Hiện có " + stats.unclassified_count + " sự kiện chưa phân loại. Hãy xác minh trước khi kết luận.", stale)
      : "Hãy xác minh sự kiện trước khi kết luận.", tips: tipsFor(unclassified), topic: unclassified };
  }

  if (/\b(tong quan|tong so|thong ke|bao nhieu su kien|tom tat)\b/.test(query)) {
    const reviewCount = stats?.review_count;
    return { text: stats
      ? withStale("Dashboard ghi nhận " + stats.total_logs + " yêu cầu từ " + stats.unique_ips + " IP nguồn. " +
        (reviewCount == null ? "Có " + stats.unclassified_count + " sự kiện chưa phân loại." : "Có " + reviewCount + " sự kiện cần xem xét."), stale)
      : "Chưa tải được thống kê. Bạn có thể bấm Làm mới ở Tổng quan rồi hỏi lại." };
  }

  return { text: "Mình hỗ trợ xem tổng quan, tìm sự kiện gần nhất theo mã và gợi ý cách xử lý SQL Injection, XSS, Command Injection hoặc Path Traversal. Bạn có thể hỏi “Xử lý XSS thế nào?” hoặc nhập mã, ví dụ “Sự kiện #12”." };
}
