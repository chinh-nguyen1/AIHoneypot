import { translate as t, useI18n } from "../i18n";
import React, { useEffect, useRef, useState } from "react";
import { createDemoEvent, fetchDemoLogs, fetchDemoVariants } from "../services/api";
import LanguageSwitch from "./LanguageSwitch";
import { dashboardSection } from "../services/connections";
const scenarios = [["SQLi", "Chèn lệnh SQL (SQLi)"], ["XSS", "Chèn mã vào trang web (XSS)"], ["CmdI", "Chèn lệnh hệ thống (CmdI)"], ["PathTraversal", "Duyệt đường dẫn (PathTraversal)"]];
export default function DemoConsole() {
  const { language } = useI18n();
  const pending = useRef(false);
  const [running, setRunning] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(false);
  const [events, setEvents] = useState([]);
  const [historyError, setHistoryError] = useState(false);
  const [variants, setVariants] = useState(null);
  const [variantsError, setVariantsError] = useState(false);
  useEffect(() => {
    let active = true;
    fetchDemoLogs().then(logs => {
      if (active) setEvents(existing => [...new Map([...existing, ...logs].map(event => [event.id, event])).values()].slice(0, 30));
    }).catch(() => {
      if (active) setHistoryError(true);
    });
    fetchDemoVariants().then(options => {
      if (active) setVariants(options);
    }).catch(() => {
      if (active) setVariantsError(true);
    });
    return () => {
      active = false;
    };
  }, []);
  useEffect(() => { document.title = t("AIHoneypot · Mô phỏng SOC"); }, [language]);
  async function run(id, variant) {
    if (pending.current) return;
    pending.current = true;
    setRunning(id + "/" + variant);
    setError(false);
    try {
      const event = await createDemoEvent(id, variant);
      setResult(event);
      setEvents(existing => [event, ...existing.filter(item => item.id !== event.id)].slice(0, 30));
    } catch {
      setError(true);
    } finally {
      setRunning(null);
      pending.current = false;
    }
  }
  return <main className="soc-main soc-demo-console">
      <div className="soc-atmosphere" aria-hidden="true">
        <i className="soc-atmosphere-light soc-atmosphere-light--mint" />
        <i className="soc-atmosphere-light soc-atmosphere-light--indigo" />
      </div>
      <header className="soc-panel soc-demo-header">
        <LanguageSwitch />
        <h1>{t("Mô phỏng sự kiện SOC")}</h1>
        <p>{t("Chọn một biến thể để tạo sự kiện mẫu và xem khuyến nghị xử lý trên dashboard. Mẫu này được tạo trong API, không gửi yêu cầu tấn công tới TechStore.")}</p>
        <a href={dashboardSection("events-demo")}>{t("Mở nhật ký mô phỏng trong SOC Dashboard")}</a>
      </header>
      {variantsError && <p role="alert">{t("Không thể tải các biến thể. Tải lại trang để thử lại.")}</p>}
      {!variants && !variantsError && <p role="status">{t("Đang tải các biến thể…")}</p>}
      <div className="soc-demo-options">
        {variants && scenarios.map(([id, label]) => <section className="soc-panel soc-demo-scenario" aria-labelledby={"demo-" + id} key={id}>
            <h2 id={"demo-" + id}>{t(label)}</h2>
            {Object.entries(variants[id] ?? {}).map(([variant, name]) => <button type="button" key={variant} disabled={running !== null} onClick={() => run(id, variant)}>
                {running === id + "/" + variant ? t("Đang tạo…") : t(name)}
              </button>)}
          </section>)}
      </div>
      {error && <p role="alert">{t("Không thể tạo sự kiện mẫu. Hãy thử lại.")}</p>}
      {result && <p className="soc-panel" role="status">{t("Đã tạo ")}<strong>#{result.id}</strong> · {t(result.demo_variant)}{t(" · Rủi ro ")}{result.risk_score}/10.
      </p>}
      <section className="soc-panel soc-window">
        <h2>{t("Nhật ký đã tạo (")}{events.length})</h2>
        {historyError && <p role="alert">{t("Chưa tải được nhật ký. Tải lại trang để thử lại.")}</p>}
        {events.length > 0 && <dl>
          {events.map(event => <div key={event.id}>
              <dt>#{event.id} · {t(scenarios.find(([id]) => id === event.attack_type)?.[1] ?? event.attack_type)}
                {event.demo_variant && " · " + t(event.demo_variant)}
              </dt>
              <dd>{event.risk_score}/10</dd>
            </div>)}
        </dl>}
      </section>
    </main>;
}
