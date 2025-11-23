"use client";

import { useState, useEffect } from "react";

export type LangCode = "tr" | "en" | "az" | "ru";

interface LanguageSwitcherProps {
  value: LangCode;
  onChange: (lang: LangCode) => void;
}

const LABELS: Record<LangCode, string> = {
  tr: "Türkçe",
  en: "English",
  az: "Azərbaycan",
  ru: "Русский",
};

export function LanguageSwitcher({ value, onChange }: LanguageSwitcherProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) return null;

  return (
    <div className="flex items-center gap-2">
      <span className="text-sm text-gray-600">Dil:</span>

      <select
        className="border rounded px-2 py-1 text-sm bg-white"
        value={value}
        onChange={(e) => onChange(e.target.value as LangCode)}
      >
        {Object.entries(LABELS).map(([code, label]) => (
          <option key={code} value={code}>
            {label}
          </option>
        ))}
      </select>
    </div>
  );
}
