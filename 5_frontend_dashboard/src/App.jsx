import { translate as t, useI18n } from "./i18n";
import React, { useCallback, useEffect, useRef, useState } from "react";
import OverviewCards from "./components/OverviewCards";
import LiveLogTable from "./components/LiveLogTable";
import AttackChart from "./components/AttackChart";
import AlertToast from "./components/AlertToast";
import SocChat from "./components/SocChat";
import DemoEvents from "./components/DemoEvents";
import Websites from "./components/Websites";
import LanguageSwitch from "./components/LanguageSwitch";
import { fetchDashboardStats, fetchDemoLogs, fetchLiveLogs, fetchPipelineStatus } from "./services/api";
import { DECOY_URL, ENVIRONMENT_LABEL } from "./services/connections";
import "./dashboard.css";
const initialState = {
  data: null,
  loading: true,
  error: null
};
const eventLinks = [["live", "events", "Bảo mật gần nhất"], ["history", "events-history", "Lịch sử bảo mật"], ["review", "events-review", "Cần xem xét"], ["priority", "events-priority", "Ưu tiên"], ["access", "events-access", "Lượt truy cập"], ["saved", "events-saved", "Đã lưu"], ["demo", "events-demo", "Mô phỏng"]];
function currentSection() {
  const section = window.location.hash.slice(1);
  return section && section !== "advisor" ? section : "overview";
}
function nextState(result, previous) {
  if (result.status === "fulfilled") {
    return {
      data: result.value,
      loading: false,
      error: null
    };
  }
  return {
    ...previous,
    loading: false,
    error: result.reason instanceof Error ? result.reason.message : t("Không thể tải dữ liệu.")
  };
}
function updateHeroTilt(event) {
  if (event.pointerType !== "mouse") return;
  const hero = event.currentTarget;
  const {
    left,
    top,
    width,
    height
  } = hero.getBoundingClientRect();
  const x = (event.clientX - left) / width - 0.5;
  const y = (event.clientY - top) / height - 0.5;
  hero.style.setProperty("--hero-tilt-x", (-y * 14).toFixed(2) + "deg");
  hero.style.setProperty("--hero-tilt-y", (x * 18).toFixed(2) + "deg");
}
function resetHeroTilt(event) {
  event.currentTarget.style.removeProperty("--hero-tilt-x");
  event.currentTarget.style.removeProperty("--hero-tilt-y");
}
function GlassEmblem() {
  useI18n();
  return <div className="soc-hero-art" aria-hidden="true">
      <div className="soc-emblem-ring soc-emblem-ring--outer" />
      <div className="soc-emblem-ring soc-emblem-ring--inner" />
      <div className="soc-emblem-float">
        <div className="soc-emblem">
          <i className="soc-emblem-depth" />
          <i className="soc-emblem-back" />
          <i className="soc-emblem-face"><i className="soc-emblem-lock" /></i>
        </div>
      </div>
    </div>;
}
export default function App() {
  const { locale } = useI18n();
  const [statsState, setStatsState] = useState(initialState);
  const [logsState, setLogsState] = useState(initialState);
  const [demoState, setDemoState] = useState(initialState);
  const [pipeline, setPipeline] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [refreshRequest, setRefreshRequest] = useState(0);
  const [refreshing, setRefreshing] = useState(false);
  const [updatedAt, setUpdatedAt] = useState(null);
  const [activeAlert, setActiveAlert] = useState(null);
  const [chatOpen, setChatOpen] = useState(false);
  const [chatEvent, setChatEvent] = useState(null);
  const [section, setSection] = useState(currentSection);
  const previousHighRiskIds = useRef(null);
  const closeAlert = useCallback(() => setActiveAlert(null), []);
  useEffect(() => {
    const syncSection = () => setSection(currentSection());
    window.addEventListener("hashchange", syncSection);
    return () => window.removeEventListener("hashchange", syncSection);
  }, []);
  useEffect(() => {
    document.getElementById(section)?.scrollIntoView?.();
  }, [section]);
  useEffect(() => {
    let active = true;
    let timer;
    async function refresh() {
      setRefreshing(true);
      const [stats, logs, health] = await Promise.allSettled([fetchDashboardStats(), fetchLiveLogs("security"), fetchPipelineStatus()]);
      if (!active) return;
      setStatsState(previous => nextState(stats, previous));
      setLogsState(previous => nextState(logs, previous));
      setPipeline(health.status === "fulfilled" && health.value ? health.value : {
        status: "unavailable"
      });
      setRefreshing(false);
      if (stats.status === "fulfilled" && logs.status === "fulfilled") {
        setUpdatedAt(new Date());
      }
      if (logs.status === "fulfilled") {
        const highRisk = logs.value.filter(event => event.classification_status === "CLASSIFIED" && event.risk_score >= 8);
        const previousIds = previousHighRiskIds.current;
        previousHighRiskIds.current = new Set(highRisk.map(event => event.id));
        const alert = previousIds && highRisk.find(event => !previousIds.has(event.id));
        if (alert) setActiveAlert(alert);
      }
      if (autoRefresh) timer = setTimeout(refresh, 5000);
    }
    refresh();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [autoRefresh, refreshRequest]);
  const [eventMode, eventSection] = eventLinks.find(([, id]) => id === section) ?? eventLinks[0];
  const demoInterval = eventMode === "demo" ? 2000 : 5000;
  useEffect(() => {
    let active = true;
    let timer;
    async function refreshDemo() {
      const [result] = await Promise.allSettled([fetchDemoLogs()]);
      if (!active) return;
      setDemoState(previous => nextState(result, previous));
      if (autoRefresh) timer = setTimeout(refreshDemo, demoInterval);
    }
    refreshDemo();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [autoRefresh, refreshRequest, demoInterval]);
  const demoCounts = demoState.data ? {
    SQLi: 0,
    XSS: 0,
    CmdI: 0,
    PathTraversal: 0
  } : null;
  for (const event of demoState.data ?? []) {
    if (Object.hasOwn(demoCounts, event.attack_type)) demoCounts[event.attack_type] += 1;
  }
  const hasError = statsState.error || logsState.error;
  const recent = logsState.data ?? [];
  const highRiskCount = recent.filter(event => event.risk_score >= 8).length;
  function openEventChat(event) {
    setChatEvent(event);
    setChatOpen(true);
  }
  return <div className="soc-shell">
      <div className="soc-atmosphere" aria-hidden="true">
        <i className="soc-atmosphere-light soc-atmosphere-light--mint" />
        <i className="soc-atmosphere-light soc-atmosphere-light--indigo" />
      </div>
      <aside className="soc-sidebar">
        <a href="#overview" className="soc-brand"><span aria-hidden="true">◈</span><div>AIHoneypot<small>{t("Trung tâm giám sát")}</small></div></a>
        <nav aria-label={t("Điều hướng dashboard")}>
          <a href="#overview" aria-current={section === "overview" ? "location" : undefined}>
            <span aria-hidden="true">▦</span>{t("Tổng quan")}</a>
          <div className="soc-sidebar-events" role="group" aria-labelledby="soc-sidebar-events-label">
            <div className="soc-sidebar-caption" id="soc-sidebar-events-label">{t("Nhật ký sự kiện")}</div>
            {eventLinks.map(([mode, id, label]) => <a key={mode} href={"#" + id} aria-current={section === id ? "location" : undefined}>{t(label)}</a>)}
          </div>
          <a href="#websites" aria-current={section === "websites" ? "location" : undefined}>
            <span aria-hidden="true">◎</span>{t("Website")}
          </a>
          <a href={DECOY_URL} target="_blank" rel="noopener noreferrer">
            <span aria-hidden="true">↗</span>{t("Mở TechStore")}</a>
          <button type="button" className="soc-chat-launch" aria-haspopup="dialog" aria-controls="soc-chat" onClick={() => setChatOpen(true)}>
            <span aria-hidden="true">✦</span>{t("Trợ lý SOC")}</button>
        </nav>
        <LanguageSwitch />
        <div className="soc-sidebar-footer"><span className="status-dot" /> {t(ENVIRONMENT_LABEL)}</div>
      </aside>

      <main className="soc-main" id="overview">
        <header className="soc-hero" onPointerMove={updateHeroTilt} onPointerLeave={resetHeroTilt}>
          <GlassEmblem />
          <div className="soc-hero-copy">
            <div className="soc-crumb">{t("GIÁM SÁT AN NINH")}</div>
            <h1>{t("Tổng quan hệ thống")}</h1>
            <p>{t("Theo dõi truy cập, phân loại sự kiện và xem khuyến nghị từ lõi AI.")}</p>
          </div>
          <div className="soc-actions">
            <label className="soc-toggle"><input type="checkbox" checked={autoRefresh} onChange={event => setAutoRefresh(event.target.checked)} />{t(" Tự làm mới")}</label>
            <button type="button" className="soc-primary" disabled={refreshing} onClick={() => setRefreshRequest(count => count + 1)}>
              {refreshing ? t("Đang tải…") : t("Làm mới")}
            </button>
          </div>
        </header>

        <div className="soc-stream">
          <span className={hasError ? "status-dot status-dot--error" : "status-dot"} aria-hidden="true" />
          <strong>{hasError ? t("Lỗi kết nối hoặc dữ liệu API") : updatedAt ? t("API đang phản hồi") : t("Đang kết nối API")}</strong>
          {updatedAt && <span>{t("Cập nhật lúc ")}{updatedAt.toLocaleTimeString(locale)}</span>}
        </div>
        <div className="soc-stream" aria-label={t("Trạng thái bộ thu log")}>
          <span className={pipeline && pipeline.status !== "running" ? "status-dot status-dot--error" : "status-dot"} aria-hidden="true" />
          <strong>{pipeline?.status === "running" ? t("Bộ thu log đang chạy") : pipeline ? t("Bộ thu log chưa báo hoạt động") : t("Đang kiểm tra bộ thu log")}</strong>
          {pipeline?.last_ingested_at && <span>{t("Nhận log lúc ")}{new Date(pipeline.last_ingested_at).toLocaleString(locale)}</span>}
        </div>
        <OverviewCards stats={statsState.data} loading={statsState.loading} error={statsState.error} demoCounts={demoCounts} demoError={demoState.error} />

        <div className="soc-split">
          <AttackChart stats={statsState.data} loading={statsState.loading} error={statsState.error} />
          <section className="soc-panel soc-window">
            <h2>{t("Phạm vi giám sát")}</h2>
            <dl>
              <div><dt>{t("Sự kiện bảo mật gần nhất")}</dt><dd>{logsState.data ? recent.length : "—"}</dd></div>
              <div><dt>{t("Rủi ro cao trong danh sách")}</dt><dd>{logsState.data ? highRiskCount : "—"}</dd></div>
              <div><dt>{t("Nguồn phân tích")}</dt><dd>{t("Lõi phân tích AI")}</dd></div>
            </dl>
            <a href="#events">{t("Xem nhật ký ")}<span aria-hidden="true">→</span></a>
          </section>
        </div>

        {section === "websites" ? <Websites /> : eventMode === "demo" ? <DemoEvents sectionId={eventSection} onAskEvent={openEventChat} logs={demoState.data} counts={demoCounts} loading={demoState.loading} error={demoState.error} /> : <LiveLogTable key={eventMode} mode={eventMode} sectionId={eventSection} logs={logsState.data} loading={logsState.loading} error={logsState.error} onAskEvent={openEventChat} />}
        <AlertToast alertData={activeAlert} onClose={closeAlert} />
        <SocChat open={chatOpen} onClose={() => setChatOpen(false)} stats={statsState.data} logs={logsState.data} stale={Boolean(hasError)} event={chatEvent} onSelectEvent={setChatEvent} />
      </main>
    </div>;
}
