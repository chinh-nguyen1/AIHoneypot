import { translate as t, useI18n } from "../i18n";
import React from "react";
import LiveLogTable from "./LiveLogTable";
import AttackChart from "./AttackChart";
export default function DemoEvents({
  sectionId,
  onAskEvent,
  logs,
  counts,
  loading,
  error
}) {
  useI18n();
  return <div className="soc-demo-dashboard" id={sectionId}>
      <LiveLogTable mode="demo" sectionId="demo-event-table" logs={logs} loading={loading} error={error} onAskEvent={onAskEvent} />
      <div className="soc-split">
        <AttackChart stats={counts && {
        attack_counts: counts
      }} loading={loading} error={error} title={t("Phân loại sự kiện mô phỏng")} />
        <section className="soc-panel soc-window">
          <h2>{t("Số sự kiện mô phỏng")}</h2>
          <dl>
            <div><dt>{t("Tổng số")}</dt><dd>{logs?.length ?? "—"}</dd></div>
            {Object.entries(counts ?? {}).map(([type, count]) => <div key={type}><dt>{type}</dt><dd>{count}</dd></div>)}
          </dl>
        </section>
      </div>
    </div>;
}
