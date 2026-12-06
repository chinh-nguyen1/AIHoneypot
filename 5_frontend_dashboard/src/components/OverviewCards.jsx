import { translate as t, useI18n } from "../i18n";
import React, { useEffect, useId, useRef, useState } from "react";
import EventGuidance from "./EventGuidance";
function AttackGuidanceDialog({
  attack,
  onClose
}) {
  useI18n();
  const dialog = useRef(null);
  const titleId = useId();
  useEffect(() => {
    if (!dialog.current.open) dialog.current.showModal();
  }, []);
  return <dialog ref={dialog} className="soc-dialog" aria-labelledby={titleId} onClose={onClose}>
      <form method="dialog" className="soc-panel-heading">
        <h2 id={titleId}>{t(attack.label)}</h2>
        <button type="submit">{t("Đóng")}</button>
      </form>
      <EventGuidance event={{
      classification_status: "CLASSIFIED",
      attack_type: attack.type
    }} />
    </dialog>;
}
function StatusMessage({
  children,
  error = false
}) {
  useI18n();
  return <p role={error ? "alert" : "status"} style={{
    color: error ? "#ff8a80" : "#aaa"
  }}>
      {children}
    </p>;
}
function DemoCount({
  count
}) {
  useI18n();
  return <>
      <p className="soc-demo-count">{count ?? "—"}</p>
      <span className="soc-demo-count-label">{t("Mô phỏng")}</span>
    </>;
}
export default function OverviewCards({
  stats,
  loading,
  refreshing,
  error,
  demoCounts,
  demoError
}) {
  useI18n();
  const [selectedAttack, setSelectedAttack] = useState(null);
  if (!stats && !demoCounts && loading) {
    return <StatusMessage>{t("Đang tải thống kê...")}</StatusMessage>;
  }
  if (!stats && !demoCounts && error) {
    return <StatusMessage error>{t("Không thể tải thống kê: ")}{t(error)}</StatusMessage>;
  }
  if (!stats && !demoCounts) {
    return <StatusMessage>{t("Chưa có dữ liệu thống kê.")}</StatusMessage>;
  }
  const attacks = [[t("Tấn công SQL Injection"), "SQLi"], [t("Tấn công XSS"), "XSS"], [t("Tấn công chèn lệnh"), "CmdI"], [t("Duyệt đường dẫn"), "PathTraversal"]];
  const demoTotal = demoCounts ? Object.values(demoCounts).reduce((sum, count) => sum + count, 0) : null;
  return <section aria-label={t("Thống kê tổng quan")}>
      {error && <StatusMessage error>{t("Không thể cập nhật thống kê: ")}{t(error)}{stats && t(" Đang hiển thị số liệu lần tải thành công trước đó.")}
        </StatusMessage>}
      {!error && refreshing && <StatusMessage>{t("Đang cập nhật thống kê...")}</StatusMessage>}
      {stats?.total_logs === 0 && <StatusMessage>{t("Chưa có sự kiện nào được lưu.")}</StatusMessage>}
      {demoError && <StatusMessage error>{t("Không thể cập nhật số liệu mô phỏng.")}{demoCounts && t(" Đang hiển thị số liệu lần tải thành công trước đó.")}</StatusMessage>}
      <div className="soc-metrics">
        <div className="soc-metric"><h3>{t("Tổng số sự kiện")}</h3><p>{stats?.total_logs ?? "—"}</p></div>
        {attacks.map(([label, type]) => <div key={type} className="soc-metric soc-metric--attack">
            <h3><button type="button" className="soc-event-link soc-metric-link" aria-label={t("Xem cách xử lý ") + label} onClick={() => setSelectedAttack({
            label,
            type
          })}>
              {t(label)}
            </button></h3>
            <DemoCount count={demoCounts?.[type]} />
          </div>)}
        <div className="soc-metric"><h3>{t("IP duy nhất")}</h3><p>{stats?.unique_ips ?? "—"}</p></div>
        <div className="soc-metric"><h3>{t("Cần xem xét")}</h3><p>{stats?.review_count ?? "—"}</p><a href="#events-review">{t("Mở danh sách")}</a></div>
        <div className="soc-metric soc-metric--attack-total">
          <h3>{t("Tổng số tấn công")}</h3>
          <DemoCount count={demoTotal} />
        </div>
      </div>
      {selectedAttack && <AttackGuidanceDialog attack={selectedAttack} onClose={() => setSelectedAttack(null)} />}
    </section>;
}
