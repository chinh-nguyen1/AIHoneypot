import { translate as t, useI18n } from "../i18n";
import React, { useId } from "react";
import { getEventGuidance } from "../services/eventGuidance";
export default function EventGuidance({
  event
}) {
  useI18n();
  const headingId = useId();
  return <section className="soc-guidance" aria-labelledby={headingId}>
      <h3 id={headingId}>{t("Cách xử lý đề xuất")}</h3>
      <ol>
        {getEventGuidance(event).map(([title, guidance]) => <li key={title}><strong>{t(title)}</strong><p>{t(guidance)}</p></li>)}
      </ol>
    </section>;
}
