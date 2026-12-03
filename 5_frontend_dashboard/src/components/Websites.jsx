import React, { useEffect, useState } from "react";
import EventGuidance from "./EventGuidance";
import {
  createWebsite, fetchWebsiteEvents, fetchWebsites, importWebsiteLogs,
  renewWebsiteToken, websiteLogEndpoint,
} from "../services/api";

const kinds = [
  ["SECURITY", "Sự kiện bảo mật"],
  ["REVIEW", "Cần xem xét"],
  ["ACCESS", "Truy cập bình thường"],
  ["ALL", "Tất cả"],
];
const labels = Object.fromEntries(kinds);
const errorMessages = {
  WEBSITE_ALREADY_EXISTS: "Website này đã được thêm.",
  WEBSITE_INVALID_HOST: "Nhập tên miền dạng shop.example.vn.",
  WEBSITE_LOG_TOO_LARGE: "Mỗi lô tối đa 512 KB và 1.000 dòng log.",
  WEBSITE_LOG_FORMAT: "Không tìm thấy dòng access log Nginx hoặc Apache hợp lệ.",
  WEBSITE_LOG_ENCODING: "Tệp log cần dùng bảng mã UTF-8.",
};

function messageFor(error) {
  return errorMessages[error.response?.data?.detail] ?? "Không thực hiện được. Kiểm tra kết nối API rồi thử lại.";
}

function WebsiteLogs({ website, initialToken }) {
  const [token, setToken] = useState(initialToken);
  const [kind, setKind] = useState("SECURITY");
  const [pages, setPages] = useState([null]);
  const [table, setTable] = useState(null);
  const [tableError, setTableError] = useState("");
  const [action, setAction] = useState({ busy: false, error: "", notice: "" });
  const [revision, setRevision] = useState(0);
  const before = pages.at(-1);

  useEffect(() => {
    let active = true;
    let timer;
    async function load() {
      try {
        const result = await fetchWebsiteEvents(website.id, kind, before);
        if (active) {
          setTable(result);
          setTableError("");
        }
      } catch {
        if (active) setTableError("Không tải được sự kiện của website.");
      } finally {
        if (active) timer = setTimeout(load, 5000);
      }
    }
    load();
    return () => { active = false; clearTimeout(timer); };
  }, [website.id, kind, before, revision]);

  async function upload(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const file = new FormData(form).get("access-log");
    if (!file?.size || action.busy) return;
    setAction({ busy: true, error: "", notice: "" });
    try {
      const result = await importWebsiteLogs(website.id, file);
      form.reset();
      setAction({
        busy: false, error: "",
        notice: result.duplicate ? "Lô log này đã được nhập." : `Đã nhập ${result.imported} dòng. Bỏ qua ${result.skipped} dòng sai định dạng.`,
      });
      setPages([null]);
      setRevision((value) => value + 1);
      if (kind !== "ALL" && result.imported) setKind("ALL");
    } catch (error) {
      setAction({ busy: false, error: messageFor(error), notice: "" });
    }
  }

  async function replaceToken() {
    if (action.busy || !window.confirm("Tạo khóa mới sẽ ngắt kết nối của bộ gửi đang dùng khóa cũ. Tiếp tục?")) return;
    setAction({ busy: true, error: "", notice: "" });
    try {
      setToken(await renewWebsiteToken(website.id));
      setAction({ busy: false, error: "", notice: "Đã tạo khóa nhận log mới." });
    } catch (error) {
      setAction({ busy: false, error: messageFor(error), notice: "" });
    }
  }

  return (
    <>
      <div className="soc-website-source">
        <h3>{website.name} <small>{website.host}</small></h3>
        <form className="soc-website-form" onSubmit={upload}>
          <label>Tệp access log Nginx hoặc Apache<input name="access-log" type="file" accept=".log,.txt,text/plain" required /></label>
          <button className="soc-primary" disabled={action.busy}>Nhập log</button>
        </form>
        <details className="soc-website-connection" open={token ? true : undefined}>
          <summary>Kết nối bộ gửi log</summary>
          <p>Gửi từng lô access log UTF-8, tối đa 512 KB và 1.000 dòng. Với máy chủ từ xa, chuyển tiếp riêng endpoint nhận log qua kết nối HTTPS bảo mật.</p>
          <label>Địa chỉ nhận log<input readOnly value={websiteLogEndpoint(website.id)} onFocus={(event) => event.target.select()} /></label>
          <p>Phương thức <code>POST</code>, kiểu dữ liệu <code>text/plain</code>, xác thực <code>Authorization: Bearer KHÓA_NHẬN_LOG</code>.</p>
          {token && <label>Khóa nhận log<input readOnly value={token} onFocus={(event) => event.target.select()} /><small>Sao chép và lưu khóa. Khóa chỉ hiện sau khi tạo.</small></label>}
          <button type="button" disabled={action.busy} onClick={replaceToken}>Tạo khóa mới</button>
        </details>
        {action.error && <p role="alert">{action.error}</p>}
        {action.notice && <p role="status">{action.notice}</p>}
      </div>
      <div className="soc-website-toolbar">
        <label>Loại sự kiện
          <select value={kind} onChange={(event) => { setTable(null); setKind(event.target.value); setPages([null]); }}>
            {kinds.map(([value, label]) => <option value={value} key={value}>{label}</option>)}
          </select>
        </label>
        <p>{kinds.slice(0, 3).map(([value, label]) => <span key={value}>{label} <strong>{table ? table.counts[value] ?? 0 : "—"}</strong></span>)}</p>
      </div>
      {tableError && <p role="alert">{tableError}</p>}
      {table ? (
        <>
          <div className="soc-table-wrap">
            <table>
              <thead><tr><th>Thời gian</th><th>IP nguồn</th><th>Yêu cầu</th><th>HTTP</th><th>Phân loại</th></tr></thead>
              <tbody>{table.items.map((row) => (
                <tr key={row.id}>
                  <td>{new Date(row.created_at).toLocaleString("vi-VN")}</td>
                  <td>{row.client_ip}</td>
                  <td>{row.http_method} <span className="soc-website-path" title={row.request_uri}>{row.request_uri}</span></td>
                  <td>{row.http_status}</td>
                  <td>{row.event_kind === "ACCESS" ? labels.ACCESS : (
                    <details><summary>{row.attack_type ?? labels.REVIEW}</summary>
                      <EventGuidance event={{ ...row, classification_status: row.attack_type ? "CLASSIFIED" : "UNCLASSIFIED" }} />
                    </details>
                  )}</td>
                </tr>
              ))}{!table.items.length && <tr><td colSpan="5">Chưa có sự kiện trong bộ lọc này.</td></tr>}</tbody>
            </table>
          </div>
          <div className="soc-pagination" aria-label="Phân trang website">
            <button type="button" disabled={pages.length === 1} onClick={() => { setTable(null); setPages(pages.slice(0, -1)); }}>Trang trước</button>
            <button type="button" disabled={table.next_before === null} onClick={() => { setTable(null); setPages([...pages, table.next_before]); }}>Trang sau</button>
          </div>
        </>
      ) : !tableError && <p role="status">Đang tải sự kiện…</p>}
    </>
  );
}

export default function Websites() {
  const [websites, setWebsites] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [initialToken, setInitialToken] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const selected = websites.find((website) => website.id === selectedId);

  useEffect(() => {
    let active = true;
    fetchWebsites().then((items) => {
      if (active) {
        setWebsites(items);
        setSelectedId(items[0]?.id ?? "");
      }
    }).catch((failure) => { if (active) setError(messageFor(failure)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  async function add(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    setBusy(true);
    setError("");
    try {
      const { token, ...website } = await createWebsite(values.get("name").trim(), values.get("host").trim());
      setWebsites((items) => [...items, website]);
      setInitialToken(token);
      setSelectedId(website.id);
      form.reset();
    } catch (failure) {
      setError(messageFor(failure));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section id="websites" className="soc-panel soc-events soc-websites" aria-labelledby="website-title">
      <h2 id="website-title">Website</h2>
      <p className="soc-muted">Thêm nguồn access log và xem sự kiện theo từng website.</p>
      <form className="soc-website-form" onSubmit={add}>
        <label>Tên website<input name="name" placeholder="Cửa hàng online" required maxLength="80" /></label>
        <label>Tên miền<input name="host" placeholder="shop.example.vn" required maxLength="253" /></label>
        <button className="soc-primary" disabled={busy || loading}>Thêm website</button>
      </form>
      {error && <p role="alert">{error}</p>}
      {selected && (
        <>
          <label className="soc-website-select">Website đang xem
            <select value={selectedId} onChange={(event) => { setInitialToken(""); setSelectedId(event.target.value); }}>
              {websites.map((website) => <option key={website.id} value={website.id}>{website.name} · {website.host}</option>)}
            </select>
          </label>
          <WebsiteLogs key={selected.id} website={selected} initialToken={initialToken} />
        </>
      )}
    </section>
  );
}
