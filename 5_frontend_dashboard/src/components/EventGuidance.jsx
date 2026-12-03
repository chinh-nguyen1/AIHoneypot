import React, { useId } from "react";
import { getEventGuidance } from "../services/eventGuidance";

export default function EventGuidance({ event }) {
  const headingId = useId();

  return (
    <section className="soc-guidance" aria-labelledby={headingId}>
      <h3 id={headingId}>Cách xử lý đề xuất</h3>
      <ol>
        {getEventGuidance(event).map(([title, guidance]) => (
          <li key={title}><strong>{title}</strong><p>{guidance}</p></li>
        ))}
      </ol>
    </section>
  );
}
