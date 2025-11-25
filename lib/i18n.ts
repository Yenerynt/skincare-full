import tr from "../api/locales/tr.json";
import en from "../api/locales/en.json";
import az from "../api/locales/az.json";
import ru from "../api/locales/ru.json";

export type LangCode = "tr" | "en" | "az" | "ru";

const DICTS: Record<LangCode, any> = {
  tr,
  en,
  az,
  ru,
};

export function getDict(lang: LangCode) {
  return DICTS[lang] || DICTS["en"];
}
