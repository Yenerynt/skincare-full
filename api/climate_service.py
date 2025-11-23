import httpx
from datetime import datetime
from typing import Optional, Tuple, List

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
CLIMATE_URL = "https://climate-api.open-meteo.com/v1/climate"

# Ay isimlerini diller için hazırlıyoruz
MONTH_NAMES = {
    "tr": [
        "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
        "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
    ],
    "en": [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ],
    "az": [
        "Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun",
        "İyul", "Avqust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr",
    ],
    "ru": [
        "январе", "феврале", "марте", "апреле", "мае", "июне",
        "июле", "августе", "сентябре", "октябре", "ноябре", "декабре",
    ],
}


async def _geocode(
    name: str,
    country: Optional[str] = None,
) -> Optional[Tuple[float, float, str, str]]:
    """
    Şehir / ülke adından enlem-boylam bulur (Open-Meteo geocoding).
    Bir sonuç bile bulunamazsa None döner.
    """
    params = {
        "name": name,
        "count": 1,
        "language": "en",
        "format": "json",
    }
    # şehir bulunamazsa sadece ülke ile tekrar deneyeceğiz, burada zorunlu kılmayalım
    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.get(GEOCODING_URL, params=params)

    if resp.status_code != 200:
        return None

    data = resp.json()
    results = data.get("results") or []
    if not results:
        return None

    r = results[0]
    lat = float(r["latitude"])
    lon = float(r["longitude"])
    resolved_name = r.get("name") or ""
    resolved_country = r.get("country") or ""
    return lat, lon, resolved_name, resolved_country


async def _get_monthly_climate(
    lat: float,
    lon: float,
) -> Tuple[Optional[List[float]], Optional[List[float]]]:
    """
    Verilen koordinat için aylık ortalama sıcaklık ve bağıl nemi döner.
    Open-Meteo iklim API'sini kullanır.
    Hiçbir şey alınamazsa (None, None) döner.
    """
    params = {
        "latitude": lat,
        "longitude": lon,
        # 1991–2020 klimatoloji ortalamaları
        "start_year": 1991,
        "end_year": 2020,
        "timezone": "UTC",
        "monthly": "temperature_2m_mean,relative_humidity_2m_mean",
    }

    async with httpx.AsyncClient(timeout=8.0) as client:
        resp = await client.get(CLIMATE_URL, params=params)

    if resp.status_code != 200:
        return None, None

    data = resp.json()
    monthly = data.get("monthly") or {}
    temps = monthly.get("temperature_2m_mean")
    hums = monthly.get("relative_humidity_2m_mean")
    return temps, hums


def _build_climate_sentence(
    lang: str,
    location_label: str,
    month_index: int,
    temp_c: Optional[float],
    humidity: Optional[float],
) -> Optional[str]:
    """
    Sıcaklık + nem değerine göre kısa, şehir/ülke bazlı bir cümle üretir.
    Ör: “İstanbul'da Mart ayı genellikle serin geçebilir. Bu dönemde...”
    """
    if not location_label:
        return None

    base_lang = lang if lang in MONTH_NAMES else "en"
    month_names = MONTH_NAMES[base_lang]
    if not (0 <= month_index < 12):
        month_index = 0
    month_name = month_names[month_index]

    # Sıcaklık kategorisi
    if temp_c is None:
        temp_cat_tr = "farklı hava koşulları"
        temp_cat_en = "variable weather conditions"
        temp_cat_az = "fərqli hava şəraiti"
        temp_cat_ru = "разные погодные условия"
    else:
        if temp_c <= 5:
            temp_cat_tr = "soğuk"
            temp_cat_en = "cold"
            temp_cat_az = "soyuq"
            temp_cat_ru = "холодной"
        elif temp_c <= 15:
            temp_cat_tr = "serin"
            temp_cat_en = "cool"
            temp_cat_az = "sərin"
            temp_cat_ru = "прохладной"
        elif temp_c <= 25:
            temp_cat_tr = "ılıman"
            temp_cat_en = "mild"
            temp_cat_az = "mülayim"
            temp_cat_ru = "умеренной"
        else:
            temp_cat_tr = "sıcak"
            temp_cat_en = "warm to hot"
            temp_cat_az = "isti"
            temp_cat_ru = "тёплой или жаркой"

    # Nem kategorisi
    hum_sentence_tr = ""
    hum_sentence_en = ""
    hum_sentence_az = ""
    hum_sentence_ru = ""

    if humidity is not None:
        if humidity < 40:
            hum_sentence_tr = "Bu dönemde hava daha kuru olabilir ve cildinin su kaybı artabilir."
            hum_sentence_en = "During this period, the air can be quite dry and your skin may lose moisture more easily."
            hum_sentence_az = "Bu dövrdə hava daha quru ola bilər və dəriniz daha tez nəmini itirə bilər."
            hum_sentence_ru = "В этот период воздух может быть достаточно сухим, и кожа легче теряет влагу."
        elif humidity > 65:
            hum_sentence_tr = "Bu dönemde hava daha nemli olabilir ve gözeneklerin daha kolay tıkanmasına neden olabilir."
            hum_sentence_en = "During this period, the air can be quite humid, which may make your pores clog more easily."
            hum_sentence_az = "Bu dövrdə hava daha rütubətli ola bilər və məsamələrin daha asan tıxanmasına səbəb ola bilər."
            hum_sentence_ru = "В этот период воздух может быть достаточно влажным, что способствует более лёгкому закупориванию пор."
        else:
            hum_sentence_tr = "Bu dönemde hava genel olarak dengeli sayılabilir, yine de bariyerini korumak önemlidir."
            hum_sentence_en = "During this period, the weather is fairly balanced, but protecting your skin barrier is still important."
            hum_sentence_az = "Bu dövrdə hava əsasən balanslıdır, amma dəri baryerini qorumaq yenə də vacibdir."
            hum_sentence_ru = "В этот период погода довольно сбалансированная, но всё же важно беречь кожный барьер."

    if base_lang == "tr":
        if temp_c is None:
            first = f"{location_label}'da {month_name} ayı farklı hava koşulları gösterebilir."
        else:
            first = f"{location_label}'da {month_name} ayı genellikle {temp_cat_tr} geçebilir."
        end = "Aşağıdaki cilt bakım önerileri bu koşulları da dikkate alarak hazırlanmıştır."
        return " ".join([first, hum_sentence_tr, end]).strip()

    if base_lang == "en":
        if temp_c is None:
            first = f"In {location_label}, {month_name} can have variable weather conditions."
        else:
            first = f"In {location_label}, {month_name} is usually {temp_cat_en}."
        end = "The skincare advice in this report takes these conditions into account."
        return " ".join([first, hum_sentence_en, end]).strip()

    if base_lang == "az":
        if temp_c is None:
            first = f"{location_label} şəhərində {month_name} ayı fərqli hava şəraiti göstərə bilər."
        else:
            first = f"{location_label} şəhərində {month_name} ayı adətən {temp_cat_az} keçir."
        end = "Bu hesabatdakı dəriyə qulluq tövsiyələri bu şəraiti də nəzərə alır."
        return " ".join([first, hum_sentence_az, end]).strip()

    if base_lang == "ru":
        # Ru için ay ismi zaten “в {месяце}” haline yakın
        if temp_c is None:
            first = f"В {month_name} в регионе {location_label} могут наблюдаться разные погодные условия."
        else:
            first = f"В {month_name} в регионе {location_label} погода обычно бывает {temp_cat_ru}."
        end = "Рекомендации по уходу за кожей в этом отчёте учитывают такие условия."
        return " ".join([first, hum_sentence_ru, end]).strip()

    return None


async def get_location_climate_sentence(
    city: Optional[str],
    country: Optional[str],
    lang: str,
) -> Optional[str]:
    """
    Şehir + ülke + dil bilgisine göre kısa bir iklim-cilt cümlesi döner.
    Şehir bulunamazsa ülkeye düşer, o da olmazsa None döner.
    API hatalarında da None döner (rapor bozulmaz).
    """
    try:
        # 1) Önce şehir (varsa)
        resolved = None
        if city:
            resolved = await _geocode(city, None)

        # 2) Şehirle sonuç yoksa, ülkeyi dene
        if not resolved and country:
            resolved = await _geocode(country, None)

        if not resolved:
            return None

        lat, lon, resolved_name, resolved_country = resolved

        temps, hums = await _get_monthly_climate(lat, lon)
        if not temps or len(temps) < 12:
            return None

        month_index = datetime.utcnow().month - 1
        if month_index < 0 or month_index >= len(temps):
            month_index = 0

        temp_c = temps[month_index]
        humidity = None
        if hums and len(hums) > month_index:
            humidity = hums[month_index]

        # Şehir ismi varsa onu, yoksa ülkeyi kullan
        location_label = city or resolved_name or country or resolved_country
        if not location_label:
            return None

        return _build_climate_sentence(
            lang=lang,
            location_label=location_label,
            month_index=month_index,
            temp_c=temp_c,
            humidity=humidity,
        )
    except Exception:
        # Herhangi bir hata durumunda raporu bozmayalım
        return None

