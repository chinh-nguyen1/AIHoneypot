import { translate as t, useI18n } from "../i18n";
import React, { useEffect, useRef, useState } from "react";
import { askGemini } from "../services/api";
import { answerSocQuestion, getQuestionEventId } from "../services/socChat";
import "./socChat.css";
const suggestedQuestions = ["Tóm tắt tổng quan", "Sự kiện rủi ro cao", "Xử lý XSS thế nào?"];
const eventQuestions = ["Tóm tắt sự kiện này", "Có đủ dữ liệu để kết luận chưa?", "Nên xử lý thế nào?"];
const geminiErrors = {
  GEMINI_NOT_CONFIGURED: "Chưa cấu hình Gemini trên máy chủ.",
  GEMINI_CONFIGURATION_ERROR: "Gemini từ chối yêu cầu. Hãy kiểm tra khóa và tên mô hình.",
  CHAT_ORIGIN_NOT_ALLOWED: "Gemini chỉ khả dụng khi mở dashboard tại localhost.",
  CHAT_LIMIT: "Đã đến giới hạn hỏi của trợ lý. Hãy thử lại sau.",
  GEMINI_QUOTA: "Gemini đã đến giới hạn sử dụng. Hãy thử lại sau.",
  GEMINI_TIMEOUT: "Gemini phản hồi quá lâu. Bạn có thể thử lại.",
  EVENT_NOT_FOUND: "Không tìm thấy sự kiện trong cơ sở dữ liệu."
};
export default function SocChat({
  open,
  onClose,
  stats,
  logs,
  stale,
  event,
  onSelectEvent
}) {
  useI18n();
  const dialog = useRef(null);
  const input = useRef(null);
  const transcript = useRef(null);
  const [draft, setDraft] = useState("");
  const [turns, setTurns] = useState([]);
  const pending = useRef(false);
  useEffect(() => {
    const panel = dialog.current;
    if (open && !panel.open) {
      panel.showModal();
      input.current.focus();
    }
    if (!open && panel.open) panel.close();
  }, [open]);
  useEffect(() => {
    if (open) transcript.current.scrollTop = transcript.current.scrollHeight;
  }, [open, turns]);
  async function ask(question) {
    const text = question.trim();
    if (!text || pending.current) return;
    const requestedId = getQuestionEventId(text);
    const eventId = requestedId ?? (event ? String(event.id) : null);
    const matchingEvent = eventId === String(event?.id) ? event : logs?.find(item => String(item.id) === eventId);
    if (requestedId) onSelectEvent(matchingEvent ?? {
      id: requestedId
    });
    const previous = turns.filter(turn => turn.eventId === eventId).slice(-4);
    const fallbackLogs = matchingEvent?.classification_status && !logs?.includes(matchingEvent) ? [matchingEvent, ...(logs ?? [])] : logs;
    const fallback = answerSocQuestion(eventId ? t("Sự kiện #") + eventId : text, {
      stats,
      logs: fallbackLogs,
      stale
    }, previous.at(-1)?.answer);
    pending.current = true;
    setTurns(history => [...history, {
      question: text,
      eventId,
      answer: null
    }]);
    setDraft("");
    input.current.focus();
    let answer;
    try {
      const reply = await askGemini(text, eventId, previous.map(turn => turn.question));
      answer = {
        text: reply,
        source: "Gemini"
      };
    } catch (error) {
      const code = error?.response?.data?.detail;
      answer = code === "EVENT_NOT_FOUND" ? {
        text: t(geminiErrors[code]) + t(" Hãy chọn mã khác trong Nhật ký sự kiện.")
      } : {
        ...fallback,
        notice: geminiErrors[code] ?? t("Tạm thời không kết nối được với Gemini."),
        source: t("Hướng dẫn có sẵn")
      };
    } finally {
      pending.current = false;
    }
    setTurns(history => history.map((turn, index) => index === history.length - 1 ? {
      ...turn,
      answer
    } : turn));
  }
  const waiting = turns.length > 0 && !turns.at(-1).answer;
  return <dialog id="soc-chat" ref={dialog} className="soc-dialog soc-chat" aria-labelledby="soc-chat-title" onClose={onClose}>
      <div className="soc-chat-layout">
        <header className="soc-chat-header">
          <span className="soc-chat-icon" aria-hidden="true">✦</span>
          <div>
            <h2 id="soc-chat-title">{t("Trợ lý SOC")}</h2>
            <p>{t("Hỏi Gemini về nhật ký và cách xử lý sự kiện")}</p>
          </div>
          <button className="soc-chat-close" type="button" aria-label={t("Đóng trợ lý")} onClick={onClose}>{t("×")}</button>
        </header>

        {event && <div className="soc-chat-context">
          <strong>{t("Đang hỏi về sự kiện")}{String(event.id).startsWith("DEMO-") ? t(" mô phỏng") : ""} #{event.id}</strong>
          {event.demo_variant && <span>{t(event.demo_variant)}</span>}
          <button type="button" onClick={() => onSelectEvent(null)}>{t("Về tổng quan")}</button>
        </div>}
        <div className="soc-chat-log" ref={transcript} role="log" aria-label={t("Cuộc trò chuyện")}>
          <p className="soc-chat-answer">{t("Bạn muốn xem sự kiện nào hoặc cần xử lý loại tấn công nào?")}</p>
          {turns.map(({
          question,
          answer
        }, index) => <div className="soc-chat-turn" key={index}>
              <p className="soc-chat-question">{question}</p>
              <div className="soc-chat-answer">
                {!answer ? <p>{t("Đang hỏi Gemini…")}</p> : <>
                  {answer.notice && <p className="soc-chat-notice">{t(answer.notice)}</p>}
                  {answer.source && <strong className="soc-chat-source">{t(answer.source)}{turns[index].eventId ? " · #" + turns[index].eventId : ""}</strong>}
                  <p className="soc-chat-answer-text">{answer.text}</p>
                  {answer.tips?.length > 0 && <ol>{answer.tips.map(tip => <li key={tip}>{tip}</li>)}</ol>}
                  {answer.items?.length > 0 && <ul>{answer.items.map(item => <li key={item}>{item}</li>)}</ul>}
                </>}
              </div>
            </div>)}
        </div>

        <div className="soc-chat-suggestions">
          {(event ? eventQuestions : suggestedQuestions).map(question => <button key={question} type="button" disabled={waiting} onClick={() => ask(t(question))}>{t(question)}</button>)}
        </div>
        <form className="soc-chat-form" onSubmit={event => {
        event.preventDefault();
        ask(draft);
      }}>
          <input ref={input} aria-label={t("Câu hỏi cho Trợ lý SOC")} placeholder={t("Nhập câu hỏi hoặc mã sự kiện…")} value={draft} onChange={event => setDraft(event.target.value)} maxLength={350} />
          <button type="submit" className="soc-primary" disabled={waiting || !draft.trim()}>{t("Gửi")}</button>
        </form>
      </div>
    </dialog>;
}
