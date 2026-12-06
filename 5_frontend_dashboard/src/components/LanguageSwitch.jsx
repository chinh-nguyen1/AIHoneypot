import React from "react";
import { useI18n } from "../i18n";

export default function LanguageSwitch() {
  const { language, setLanguage, t } = useI18n();
  return (
    <label className="soc-language-switch">
      <span>{t("Ngôn ngữ")}</span>
      <select aria-label={t("Chọn ngôn ngữ")} value={language} onChange={(event) => setLanguage(event.target.value)}>
        <option value="vi" lang="vi">Tiếng Việt</option>
        <option value="en" lang="en">English</option>
      </select>
    </label>
  );
}
