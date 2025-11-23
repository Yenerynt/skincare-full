import tr from "../locales/tr.json";
import en from "../locales/en.json";
import az from "../locales/az.json";
import ru from "../locales/ru.json";

export const dictionaries: any = {
  tr,
  en,
  az,
  ru,
};

export function getDict(lang: string) {
  return dictionaries[lang] || dictionaries["en"];
}
