import { useEffect, useSyncExternalStore } from "react";
import messages from "./messages.json";
import demoMessages from "./demoMessages.json";

export const LANGUAGE_KEY = "aihoneypot.soc.language.v1";
export const DEFAULT_LANGUAGE = "vi";
const supported = (value) => value === "vi" || value === "en";
function readLanguage() {
  try {
    const saved = window.localStorage.getItem(LANGUAGE_KEY);
    return supported(saved) ? saved : DEFAULT_LANGUAGE;
  } catch {
    return DEFAULT_LANGUAGE;
  }
}
let language = readLanguage();
const listeners = new Set();
const catalog = { ...messages, ...demoMessages };
const reverse = new Map(Object.entries(catalog).map(([vi, en]) => [en, vi]));
const escapeRegex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const templates = Object.entries(catalog).filter(([key]) => /\{\w+\}/.test(key)).map(([vi, en]) => {
  const names = [];
  const pattern = vi.split(/(\{\w+\})/).map((part) => {
    if (/^\{\w+\}$/.test(part)) { names.push(part.slice(1, -1)); return "(.+?)"; }
    return escapeRegex(part);
  }).join("");
  return { pattern: new RegExp("^" + pattern + "$"), names, en };
});

export function getLanguage() { return language; }
export function getLocale() { return language === "en" ? "en-US" : "vi-VN"; }

// Source text stays canonical Vietnamese. Unknown text is preserved, never
// machine-translated: payloads, IDs and provider answers are evidence, not UI.
export function translate(source, values = {}, targetLanguage = language) {
  if (typeof source !== "string") return source;
  const key = source.trim();
  let translated = targetLanguage === "en" ? catalog[key] : reverse.get(key);
  if (translated === undefined && targetLanguage === "en") {
    for (const template of templates) {
      const match = template.pattern.exec(key);
      if (match) {
        translated = template.en.replace(/\{(\w+)\}/g, (_, name) => match[template.names.indexOf(name) + 1]);
        break;
      }
    }
  }
  translated ??= key;
  translated = translated.replace(/\{(\w+)\}/g, (placeholder, name) =>
    Object.prototype.hasOwnProperty.call(values, name) ? String(values[name]) : placeholder);
  return source.slice(0, source.length - source.trimStart().length) + translated +
    source.slice(source.trimEnd().length);
}

function announce() {
  document.documentElement.lang = language;
  listeners.forEach((listener) => listener());
}

export function setLanguage(next) {
  if (!supported(next)) return;
  language = next;
  try { window.localStorage.setItem(LANGUAGE_KEY, next); } catch { /* Keep the selection for this session. */ }
  announce();
}

if (typeof window !== "undefined") {
  window.addEventListener("storage", (event) => {
    if (event.key !== LANGUAGE_KEY && event.key !== null) return;
    language = readLanguage();
    announce();
  });
}

function subscribe(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function useI18n() {
  const current = useSyncExternalStore(subscribe, getLanguage, () => DEFAULT_LANGUAGE);
  useEffect(() => { document.documentElement.lang = current; }, [current]);
  return { language: current, locale: getLocale(), t: translate, setLanguage };
}
