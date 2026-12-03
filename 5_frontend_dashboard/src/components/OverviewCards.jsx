import React, { useEffect, useId, useRef, useState } from "react";
import EventGuidance from "./EventGuidance";

function AttackGuidanceDialog({ attack, onClose }) {
  const dialog = useRef(null);
  const titleId = useId();

  useEffect(() => {
    if (!dialog.current.open) dialog.current.showModal();
  }, []);

  return (
    <dialog ref={dialog} className="soc-dialog" aria-labelledby={titleId} onClose={onClose}>
      <form method="dialog" className="soc-panel-heading">
        <h2 id={titleId}>{attack.label}</h2>
        <button type="submit">Đóng</button>
      </form>
      <EventGuidance event={{ classification_status: "CLASSIFIED", attack_type: attack.type }} />
    </dialog>
  );
}

function StatusMessage({ children, error = false }) {
  return (
    <p role={error ? "alert" : "status"} style={{ color: error ? "#ff8a80" : "#aaa" }}>
      {children}
    </p>
  );
}

function DemoCount({ count }) {
  return (
    <>
      <p className="soc-demo-count">{count ?? "—"}</p>
      <span className="soc-demo-count-label">Mô phỏng</span>
    </>
  );
}

export default function OverviewCards({
  stats,
  loading,
  refreshing,
  error,
  demoCounts,
  demoError,
}) {
  const [selectedAttack, setSelectedAttack] = useState(null);

  if (!stats && !demoCounts && loading) {
    return <StatusMessage>Đang tải thống kê...</StatusMessage>;
  }
  if (!stats && !demoCounts && error) {
    return <StatusMessage error>Không thể tải thống kê: {error}</StatusMessage>;
  }
  if (!stats && !demoCounts) {
    return <StatusMessage>Chưa có dữ liệu thống kê.</StatusMessage>;
  }

  const attacks = [
    ["Tấn công SQL Injection", "SQLi"],
    ["Tấn công XSS", "XSS"],
    ["Command Injection", "CmdI"],
    ["Path Traversal", "PathTraversal"],
  ];
  const demoTotal = demoCounts ? Object.values(demoCounts).reduce((sum, count) => sum + count, 0) : null;

  return (
    <section aria-label="Thống kê tổng quan">
      {error && (
        <StatusMessage error>
          Không thể cập nhật thống kê: {error}{stats && " Đang hiển thị số liệu lần tải thành công trước đó."}
        </StatusMessage>
      )}
      {!error && refreshing && (
        <StatusMessage>Đang cập nhật thống kê...</StatusMessage>
      )}
      {stats?.total_logs === 0 && (
        <StatusMessage>Chưa có sự kiện nào được lưu.</StatusMessage>
      )}
      {demoError && <StatusMessage error>Không thể cập nhật số liệu mô phỏng.{demoCounts && " Đang hiển thị số liệu lần tải thành công trước đó."}</StatusMessage>}
      <div className="soc-metrics">
        <div className="soc-metric"><h3>Tổng số sự kiện</h3><p>{stats?.total_logs ?? "—"}</p></div>
        {attacks.map(([label, type]) => (
          <div key={type} className="soc-metric soc-metric--attack">
            <h3><button type="button" className="soc-event-link soc-metric-link"
              aria-label={"Xem cách xử lý " + label} onClick={() => setSelectedAttack({ label, type })}>
              {label}
            </button></h3>
            <DemoCount count={demoCounts?.[type]} />
          </div>
        ))}
        <div className="soc-metric"><h3>IP duy nhất</h3><p>{stats?.unique_ips ?? "—"}</p></div>
        <div className="soc-metric"><h3>Cần xem xét</h3><p>{stats?.review_count ?? "—"}</p><a href="#events-review">Mở danh sách</a></div>
        <div className="soc-metric soc-metric--attack-total">
          <h3>Tổng số tấn công</h3>
          <DemoCount count={demoTotal} />
        </div>
      </div>
      {selectedAttack && <AttackGuidanceDialog attack={selectedAttack} onClose={() => setSelectedAttack(null)} />}
    </section>
  );
}
