from pathlib import Path
import json
from functools import lru_cache

BASE_DIR = Path(__file__).resolve().parent

SUPPORTED_LANGS = {"az", "en", "ru", "tr"}

COUNTRY_TO_LANG = {
    "AZ": "az",
    "TR": "tr",
    "RU": "ru",
    # İstersen buraya başka ülke -> dil eşlemeleri de eklersin
}


def normalize_lang(lang: str | None) -> str:
    if not lang:
        return "en"
    lang = lang.lower()
    if lang not in SUPPORTED_LANGS:
        return "en"
    return lang


def lang_from_country(country_code: str | None) -> str:
    if not country_code:
        return "en"
    return COUNTRY_TO_LANG.get(country_code.upper(), "en")


@lru_cache
def load_dict(lang: str) -> dict:
    lang = normalize_lang(lang)
    path = BASE_DIR / f"{lang}.json"
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def t(lang: str, key: str, **kwargs) -> str:
    """JSON içindeki bir metni getirir ve .format ile değişkenleri doldurur."""
    data = load_dict(lang)
    text = data.get(key) or load_dict("en").get(key) or key
    return text.format(**kwargs)
