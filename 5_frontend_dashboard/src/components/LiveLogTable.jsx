import React, { useEffect, useRef, useState } from "react";
import { fetchLogHistory } from "../services/api";
import { SIMULATION_URL } from "../services/connections";
import EventGuidance from "./EventGuidance";

function StateMessage({ children, error = false }) {
  return <p className="soc-log-message" role={error ? "alert" : "status"}>{children}</p>;
}

export function getEventRowKey(log) {
  return log.id;
}

function classification(log) {
  if (log.event_kind === "REVIEW") return "Cần xem xét";
  if (log.event_kind === "ACCESS" && log.classification_status === "UNCLASSIFIED") return "Lượt truy cập";
  return log.classification_status === "UNCLASSIFIED"
    ? "Chưa phân loại"
    : log.attack_type || "Phân loại không khả dụng";
}

function csvCell(value) {
  const text = String(value ?? "");
  const safeText = /^\s*[=+\-@]|^[\t\r\n]/.test(text) ? "'" + text : text;
  return '"' + safeText.replaceAll('"', '""') + '"';
}

function exportEvents(rows, demo) {
  const titles = ["ID", "Thời gian", "IP nguồn", "Phương thức", "URI", "Phân loại", "Điểm rủi ro", "Nguồn AI"];
  if (demo) titles.push("Biến thể mô phỏng");
  const data = rows.map((log) => [
    log.id, log.created_at, log.client_ip, log.http_method, log.request_uri,
    classification(log), log.risk_score, log.ai_source, ...(demo ? [log.demo_variant] : []),
  ]);
  const csv = [titles, ...data].map((row) => row.map(csvCell).join(",")).join("\r\n");
  const url = URL.createObjectURL(new Blob(["\uFEFF", csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = demo ? "aihoneypot-mo-phong.csv" : "aihoneypot-su-kien.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function EventDetails({ event, onClose, saved, onBookmark, bookmarkError, onAskEvent }) {
  const dialog = useRef(null);
  useEffect(() => {
    if (!dialog.current.open) dialog.current.showModal();
  }, []);

  const fields = [
    ["Địa chỉ IP nguồn", event.client_ip],
    ["Phương thức", event.http_method],
    ["Đường dẫn", event.request_uri],
    ["Thời gian ghi nhận", event.created_at],
    ["Phân loại", classification(event)],
    ...(event.demo_variant ? [["Biến thể mô phỏng", event.demo_variant]] : []),
    ["Nguồn AI", event.ai_source],
    ["Điểm rủi ro", event.risk_score === null ? null : event.risk_score + "/10"],
    ["Độ tin cậy", event.confidence_score === null ? null : (event.confidence_score * 100).toFixed(1) + "%"],
  ];

  return (
    <dialog ref={dialog} className="soc-dialog" aria-labelledby="event-detail-title" onClose={onClose}>
      <form method="dialog" className="soc-panel-heading">
        <h2 id="event-detail-title">Chi tiết sự kiện #{event.id}</h2>
        <button type="submit">Đóng</button>
      </form>
      <dl>{fields.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value ?? "—"}</dd></div>)}</dl>
      {event.event_kind !== "ACCESS" && <EventGuidance event={event} />}
      {event.recommendation && <details className="soc-guidance-source">
        <summary>Nhận xét gốc từ lõi phân tích</summary>
        <p>{event.recommendation}</p>
      </details>}
      {onBookmark && <button type="button" aria-pressed={saved} onClick={onBookmark}>{saved ? "Bỏ đánh dấu" : "Đánh dấu để xem lại"}</button>}
      {onAskEvent && <button type="button" className="soc-ask-event" onClick={() => {
        dialog.current.close();
        onAskEvent(event);
      }}>Hỏi Gemini về sự kiện này</button>}
      {bookmarkError && <StateMessage error>{bookmarkError}</StateMessage>}
    </dialog>
  );
}


const bookmarkKey = "aihoneypot.soc.bookmarks.v1";
function bookmarkId(log) {
  return String(getEventRowKey(log)) + "@" + log.created_at;
}

function readBookmarks() {
  try {
    const data = JSON.parse(localStorage.getItem(bookmarkKey) || "[]");
    return Array.isArray(data) ? data.filter((item) => item &&
      typeof item.created_at === "string" && typeof item.request_uri === "string") : [];
  } catch {
    return [];
  }
}

export default function LiveLogTable({ logs, loading, refreshing, error, mode = "live", sectionId = "events", onAskEvent }) {
  const [search, setSearch] = useState("");
  const [appliedSearch, setAppliedSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [period, setPeriod] = useState("all");
  const [cursors, setCursors] = useState([null]);
  const [revision, setRevision] = useState(0);
  const [pageState, setPageState] = useState(null);
  const [bookmarks, setBookmarks] = useState(readBookmarks);
  const [bookmarkError, setBookmarkError] = useState("");
  const [selected, setSelected] = useState(null);

  const remoteScope = { history: "security", priority: "security", review: "review", access: "access" }[mode];
  const remote = Boolean(remoteScope);
  const before = cursors[cursors.length - 1];
  const requestKey = JSON.stringify([mode, before, appliedSearch, period, filter, revision]);

  useEffect(() => {
    if (!remote) return;
    let active = true;
    fetchLogHistory({
      before,
      search: appliedSearch,
      period,
      status: mode === "priority" ? "all" : filter,
      highRisk: mode === "priority" || filter === "high",
      scope: remoteScope,
    }).then(
      (data) => { if (active) setPageState({ key: requestKey, data }); },
      (failure) => { if (active) setPageState({ key: requestKey, error: failure.message }); },
    );
    return () => { active = false; };
  }, [remote, remoteScope, before, appliedSearch, period, filter, mode, requestKey]);

  function submitSearch(event) {
    event.preventDefault();
    setAppliedSearch(search.trim());
    setCursors([null]);
    setRevision((value) => value + 1);
  }

  function toggleBookmark(log) {
    const exists = bookmarks.some((bookmark) => bookmarkId(bookmark) === bookmarkId(log));
    const next = exists
      ? bookmarks.filter((bookmark) => bookmarkId(bookmark) !== bookmarkId(log))
      : [log, ...bookmarks];
    try {
      localStorage.setItem(bookmarkKey, JSON.stringify(next));
      setBookmarks(next);
      setBookmarkError("");
    } catch {
      setBookmarkError("Trình duyệt không lưu được dấu sự kiện.");
    }
  }

  const page = pageState?.key === requestKey ? pageState : null;
  const rowsSource = remote ? page?.data?.items : mode === "saved" ? bookmarks : logs;
  const available = Array.isArray(rowsSource) ? rowsSource : [];
  const isLoading = remote ? !page : (mode === "live" || mode === "demo") && loading;
  const listError = remote ? page?.error : mode === "saved" ? null : error;
  const query = search.trim().toLowerCase();
  const rows = remote ? available : available.filter((log) => {
    const matches = [log.id, log.client_ip, log.request_uri, log.http_method, classification(log), log.demo_variant ?? ""]
      .some((value) => String(value).toLowerCase().includes(query));
    const statusMatches = filter === "all" || filter === log.classification_status ||
      (filter === "high" && log.risk_score >= 8);
    return matches && statusMatches;
  });
  function openEvent(log) {
    setSelected(log);
    setBookmarkError("");
  }

  const [title, description] = {
    live: ["Sự kiện bảo mật gần nhất", "10 sự kiện tấn công hoặc cần xem xét gần nhất."],
    history: ["Lịch sử bảo mật", "Tra cứu sự kiện tấn công và sự kiện cần xem xét."],
    priority: ["Sự kiện ưu tiên", "Sự kiện tấn công có điểm rủi ro từ 8/10."],
    review: ["Cần xem xét", "Yêu cầu có dấu hiệu cần xác minh và chưa có nhãn tấn công."],
    access: ["Nhật ký lượt truy cập", "Lượt truy cập thông thường hoặc chưa ghi nhận dấu hiệu cần xem xét."],
    saved: ["Sự kiện đã lưu", "Các dấu sự kiện được lưu trong trình duyệt này."],
    demo: ["Nhật ký mô phỏng", "Dữ liệu mẫu để trình diễn mức rủi ro và khuyến nghị xử lý."],
  }[mode];

  return (
    <section className="soc-panel soc-events" id={sectionId} aria-labelledby="events-title">
      <div className="soc-panel-heading">
        <div><h2 id="events-title">{title}</h2><p>{description}</p></div>
        {mode === "demo" && <a href={SIMULATION_URL}>Mở trang mô phỏng</a>}
        <button type="button" onClick={() => exportEvents(rows, mode === "demo")} disabled={!rows.length}>Xuất CSV trang này</button>
      </div>
      <form className="soc-filters soc-history-filters" onSubmit={submitSearch}>
        <label>Tìm sự kiện<input type="search" maxLength={160} placeholder="IP, URI, phương thức hoặc mã…" value={search} onChange={(event) => setSearch(event.target.value)} /></label>
        {!["priority", "review", "access"].includes(mode) && <label>Phân loại<select value={filter} onChange={(event) => { setFilter(event.target.value); setCursors([null]); }}>
          <option value="all">Tất cả</option><option value="CLASSIFIED">Đã phân loại</option>
          <option value="UNCLASSIFIED">{mode === "live" || mode === "history" ? "Cần xem xét" : "Chưa phân loại"}</option>
          {!remote && <option value="high">Rủi ro cao (≥ 8)</option>}
        </select></label>}
        {remote && <label>Thời gian<select value={period} onChange={(event) => { setPeriod(event.target.value); setCursors([null]); }}>
          <option value="all">Mọi thời điểm</option><option value="24h">24 giờ qua</option>
          <option value="7d">7 ngày qua</option><option value="30d">30 ngày qua</option>
        </select></label>}
        {remote && <button type="submit">Tìm / làm mới</button>}
      </form>
      {remote && appliedSearch && <p className="soc-result-count">Từ khóa đang áp dụng: {appliedSearch}</p>}
      {listError && <StateMessage error>Không thể cập nhật log: {listError}{available.length > 0 && " Đang hiển thị dữ liệu lần tải thành công trước đó."}</StateMessage>}
      {mode === "live" && !listError && refreshing && <StateMessage>Đang cập nhật danh sách sự kiện...</StateMessage>}
      {isLoading && !available.length && <StateMessage>Đang tải sự kiện...</StateMessage>}
      {!isLoading && !listError && !Array.isArray(rowsSource) && <StateMessage error>Danh sách sự kiện không khả dụng.</StateMessage>}
      {!isLoading && !listError && Array.isArray(rowsSource) && !rows.length && <StateMessage>
        {mode === "saved" && !available.length ? "Chưa có sự kiện được đánh dấu."
          : mode === "live" && !available.length ? "Chưa có sự kiện bảo mật trong danh sách."
          : mode === "demo" && !available.length ? "Chưa có sự kiện mẫu. Mở trang mô phỏng để tạo sự kiện."
          : "Không có sự kiện khớp bộ lọc."}
      </StateMessage>}
      {rows.length > 0 && <div className="soc-table-wrap"><table>
        <thead><tr>{["Mã", "IP nguồn", "Phương thức", "URI", "Phân loại AI", ...(mode === "demo" ? ["Biến thể"] : []), "Rủi ro", "Thời gian"].map((label) => <th key={label} scope="col">{label}</th>)}</tr></thead>
        <tbody>{rows.map((log) => <tr key={bookmarkId(log)}>
          <td><button className="soc-event-link" type="button" onClick={() => openEvent(log)} aria-label={"Xem chi tiết sự kiện " + log.id}>#{log.id}</button></td>
          <td><code>{log.client_ip}</code></td><td><span className="soc-tag">{log.http_method}</span></td>
          <td className="soc-uri"><code>{log.request_uri}</code></td>
          <td>{log.classification_status === "CLASSIFIED" && log.attack_type && log.attack_type !== "Normal"
            ? <button className="soc-event-link" type="button" onClick={() => openEvent(log)}
                aria-label={"Xem cách xử lý " + log.attack_type + " cho sự kiện " + log.id}>
                {classification(log)}
              </button>
            : classification(log)}</td>
          {mode === "demo" && <td>{log.demo_variant ?? "—"}</td>}
          <td>{log.risk_score === null ? "—" : log.risk_score + "/10"}</td><td>{log.created_at}</td>
        </tr>)}</tbody>
      </table></div>}
      {remote ? <div className="soc-pagination" aria-label="Phân trang sự kiện">
        <p className="soc-result-count" aria-live="polite">Trang {cursors.length}{page?.data && " · " + rows.length + " sự kiện"}</p>
        <div>
          <button type="button" disabled={isLoading || cursors.length === 1} onClick={() => setCursors(cursors.slice(0, -1))}>Trang trước</button>
          <button type="button" disabled={!page?.data?.next_before} onClick={() => setCursors([...cursors, page.data.next_before])}>Trang sau</button>
        </div>
      </div> : available.length > 0 && <p className="soc-result-count">Hiển thị {rows.length} / {available.length} sự kiện</p>}
      {selected && <EventDetails event={selected} onClose={() => setSelected(null)}
        saved={bookmarks.some((item) => bookmarkId(item) === bookmarkId(selected))}
        onBookmark={mode === "demo" ? undefined : () => toggleBookmark(selected)} bookmarkError={bookmarkError} onAskEvent={onAskEvent} />}
    </section>
  );
}
