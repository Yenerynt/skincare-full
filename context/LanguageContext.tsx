import React, { createContext, useContext, useState } from "react";
import { getDict, LangCode } from "../lib/i18n";

type LanguageContextType = {
  lang: LangCode;
  dict: Record<string, string>;
  setLang: (lang: LangCode) => void;
};

const LanguageContext = createContext<LanguageContextType>({
  lang: "tr",
  dict: getDict("tr"),
  setLang: () => {},
});

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLang] = useState<LangCode>("tr");
  const dict = getDict(lang);

  return (
    <LanguageContext.Provider value={{ lang, dict, setLang }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
