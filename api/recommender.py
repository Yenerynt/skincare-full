from typing import List, Optional
from sqlalchemy.orm import Session

from models import Product
from schemas import (
    AnalysisResult,
    RecommendationResponse,
    RoutineStep,
    ProductOut,
)


# ---------------------------------------------------------
# Yardımcı fonksiyonlar – çeviriler ve metin üretimi
# ---------------------------------------------------------


def _translated_name(p: Product, lang: str) -> str:
    """
    Ürün ismini dile göre döndür.
    """
    if lang == "tr":
        return p.name_tr
    if lang == "az":
        return p.name_az or p.name_tr
    if lang == "ru":
        return p.name_ru or p.name_tr
    # default EN
    return p.name_en or p.name_tr


def _step_label(step_type: str, lang: str) -> str:
    """
    Adım tipini (Temizleyici / Cleanser vb.) dile göre çevir.
    step_type burada anahtar olarak kullanılıyor: "cleanser", "serum", "moisturizer", "sunscreen"
    """
    labels = {
        "cleanser": {
            "tr": "Temizleyici",
            "en": "Cleanser",
            "az": "Təmizləyici",
            "ru": "Очищающее средство",
        },
        "serum": {
            "tr": "Serum",
            "en": "Serum",
            "az": "Serum",
            "ru": "Сыворотка",
        },
        "moisturizer": {
            "tr": "Nemlendirici",
            "en": "Moisturizer",
            "az": "Nəmləndirici",
            "ru": "Увлажняющий крем",
        },
        "sunscreen": {
            "tr": "Güneş Koruyucu",
            "en": "Sunscreen",
            "az": "Günəş qoruyucu",
            "ru": "Солнцезащитное средство",
        },
    }

    lang_labels = labels.get(step_type, {})
    # önce istenen dil, yoksa İngilizce, o da yoksa anahtarın kendisi
    return lang_labels.get(lang) or lang_labels.get("en") or step_type


def _get_product(db: Session, pid: int) -> Optional[Product]:
    return db.query(Product).filter(Product.id == pid).first()


def _make_step(
    step_no: int,
    step_type_key: str,
    p: Product,
    lang: str,
) -> RoutineStep:
    """
    Tek bir rutin adımını oluşturur.
    step_type_key: "cleanser", "serum", "moisturizer", "sunscreen" gibi anahtar.
    """
    return RoutineStep(
        step=step_no,
        type=_step_label(step_type_key, lang),
        product=ProductOut(
            id=p.id,
            name=_translated_name(p, lang),
            url=p.url or "",
            product_type=p.product_type,
        ),
    )


# ---------------------------------------------------------
# Açıklama metinleri – eski rapordaki text kısımları
# ---------------------------------------------------------


def _make_intro(analysis: AnalysisResult, lang: str) -> str:
    skin_type = analysis.skin_type or "normal"
    problems = analysis.problems or []

    problems_text = ", ".join(problems) if problems else ""

    if lang == "tr":
        base = "Bu kişisel cilt bakım dosyası, cilt tipin ve belirttiğin cilt sorunlarına göre senin için özel olarak hazırlandı."
        if problems_text:
            base += f" Odaklandığımız başlıca sorunlar: {problems_text}."
        return base + " Aşağıda günlük sabah – akşam ve haftalık bakım önerilerini bulabilirsin."
    if lang == "az":
        base = "Bu şəxsi dəriyə qulluq faylı, dəri tipinə və qeyd etdiyin problemlərə əsasən sənin üçün hazırlanıb."
        return base
    if lang == "ru":
        base = "Этот персональный план ухода за кожей составлен на основе вашего типа кожи и указанных проблем."
        return base
    # EN
    base = "This personal skincare file is created based on your skin type and the concerns you selected."
    if problems_text:
        base += f" Main concerns we will focus on: {problems_text}."
    return base + " Below you can find your recommended morning, night and weekly routines."


def _make_skin_summary(analysis: AnalysisResult, lang: str) -> str:
    skin_type = analysis.skin_type or "normal"
    problems = analysis.problems or []

    if lang == "tr":
        base = f"Cilt tipin: {skin_type}."
        if problems:
            base += " Belirttiğin başlıca cilt sorunları: " + ", ".join(problems) + "."
        else:
            base += " Belirgin bir sorun belirtmedin; odak noktamız bariyer dengesi ve nem olacak."
        return base
    if lang == "az":
        base = f"Dəri tipin: {skin_type}."
        return base
    if lang == "ru":
        base = f"Ваш тип кожи: {skin_type}."
        return base
    # EN
    base = f"Your skin type is: {skin_type}."
    if problems:
        base += " The main concerns you mentioned are: " + ", ".join(problems) + "."
    else:
        base += " You did not select any specific concern; we will focus on barrier support and hydration."
    return base


def _make_lifestyle_tips(analysis: AnalysisResult, lang: str) -> str:
    # Şimdilik basit, ileride yaşam tarzı sorularınla zenginleştirilebilir
    if lang == "tr":
        return (
            "Genel yaşam tarzı önerileri: Günde en az 1,5–2 litre su içmeye çalış, "
            "cilt bariyerini korumak için çok sıcak suyla yıkamaktan kaçın ve "
            "her gün düzenli güneş koruyucu kullanmayı alışkanlık haline getir."
        )
    if lang == "az":
        return (
            "Gündə ən azı 1,5–2 litr su içməyə çalış, çox isti su ilə yuyunmamaq və "
            "hər gün günəş qoruyucu istifadə etmək dəri baryerini dəstəkləyir."
        )
    if lang == "ru":
        return (
            "Старайтесь выпивать не менее 1,5–2 литров воды в день, избегать очень горячей воды "
            "при умывании и использовать солнцезащитное средство каждый день."
        )
    return (
        "General lifestyle tips: Aim to drink at least 1.5–2 liters of water per day, "
        "avoid washing your face with very hot water, and use a daily sunscreen to protect your skin barrier."
    )


def _make_morning_text(analysis: AnalysisResult, lang: str) -> str:
    skin_type = analysis.skin_type or "normal"

    if lang == "tr":
        return (
            "Sabah rutininde amaç, gece boyunca biriken sebum ve kirleri nazikçe temizleyip "
            "cildi nemlendirerek güne hazırlamak. Aşağıdaki adımları her sabah düzenli uygulayabilirsin. "
            f"Cilt tipin {skin_type} olduğu için seçilen ürünler özellikle buna uygun."
        )
    if lang == "az":
        return (
            "Səhər rutinin məqsədi gecə yığılan sebum və kirləri yumşaq şəkildə təmizləmək "
            "və dəriyə günə hazır olmaq üçün nəmləndirmə təmin etməkdir."
        )
    if lang == "ru":
        return (
            "Цель утреннего ухода — мягко удалить излишки себума и загрязнения, скопившиеся за ночь, "
            "увлажнить кожу и подготовить её к дню."
        )
    return (
        "The goal of your morning routine is to gently remove excess sebum and impurities from the night, "
        "hydrate the skin and prepare it for the day. The products below are chosen to match your skin type."
    )


def _make_night_text(analysis: AnalysisResult, lang: str) -> str:
    problems = analysis.problems or []

    if lang == "tr":
        focus = ""
        if "acne" in problems or "acne_control" in problems:
            focus = " Akşam rutininde özellikle akne ve sivilce kontrolüne odaklanıyoruz."
        elif "spots" in problems or "brightening" in problems:
            focus = " Akşam rutininde leke görünümü ve ton eşitlemeye odaklanıyoruz."
        elif "redness" in problems:
            focus = " Akşam rutininde hassasiyeti ve kızarıklığı yatıştırmaya odaklanıyoruz."

        return (
            "Akşam rutini, cilt bariyerini onarmak ve gündüz maruz kaldığın dış etkenlerin etkisini azaltmak için en güçlü adım."
            + focus
            + " Aşağıdaki adımları, özellikle makyaj yaptığın veya güneş koruyucu kullandığın günlerde aksatma."
        )
    if lang == "az":
        return (
            "Axşam rutini dəri baryerini bərpa etmək və gün ərzindəki xarici təsirlərin "
            "təsirini azaltmaq üçün ən güclü addımdır."
        )
    if lang == "ru":
        return (
            "Вечерний уход помогает восстановить кожный барьер и снизить влияние факторов, "
            "с которыми кожа сталкивается в течение дня."
        )
    return (
        "Your night routine is the best time to repair the skin barrier and address specific concerns. "
        "Try not to skip these steps, especially on days when you wear makeup or sunscreen."
    )


def _make_weekly_text(analysis: AnalysisResult, lang: str) -> str:
    if lang == "tr":
        return (
            "Haftalık/dönemsel bakım adımları, gözenekleri derinlemesine arındırmak, "
            "cilt tonunu dengelemek ve bariyeri güçlendirmek için destekleyici adımlardır. "
            "Peeling ve maske gibi ürünleri haftada 1–2 kez, cilt toleransına göre kullan."
        )
    if lang == "az":
        return (
            "Həftəlik və ya dövrü qulluq addımları məsamələri dərin təmizləmək və "
            "dəri baryerini gücləndirmək üçün dəstək rolunu oynayır. Onları həftədə 1–2 dəfə istifadə et."
        )
    if lang == "ru":
        return (
            "Еженедельные процедуры помогают глубже очищать поры, выравнивать тон кожи "
            "и укреплять кожный барьер. Используйте их 1–2 раза в неделю в зависимости от чувствительности кожи."
        )
    return (
        "Weekly or periodic steps help to deeply cleanse pores, balance skin tone and support the skin barrier. "
        "Use these products 1–2 times per week depending on your skin's tolerance."
    )


# ---------------------------------------------------------
# Asıl öneri motoru
# ---------------------------------------------------------


def recommend_products(
    db: Session,
    analysis: AnalysisResult,
    lang: str = "tr",
) -> RecommendationResponse:
    """
    Basit ama işe yarar bir öneri motoru.

    - Cilt tipi ve cilt problemlerine göre sabah & akşam rutin adımlarını belirler.
    - Ürünleri ID üzerinden seçer.
    - Hem açıklama metinlerini (eski rapor) hem de ürün listelerini (yeni rapor) birleştirir.
    """

    skin_type = analysis.skin_type or "normal"
    problems = analysis.problems or []

    has_acne = "acne" in problems or "acne_control" in problems
    has_spots = "spots" in problems or "brightening" in problems
    has_redness = "redness" in problems

    morning_steps: List[RoutineStep] = []
    night_steps: List[RoutineStep] = []

    # -----------------------------
    # Sabah rutini
    # -----------------------------

    # 1) Temizleyici
    if skin_type in ("oily", "combination"):
        cleanser_id = 2  # Yüz ve Vücut Yağ Bazlı Temizleyici
    else:
        cleanser_id = 12  # Hassas ve Kuru Cilt Temizleme Jeli

    p_cleanser = _get_product(db, cleanser_id)
    if p_cleanser:
        morning_steps.append(_make_step(1, "cleanser", p_cleanser, lang))

    # 2) Serum
    if has_acne:
        serum_id = 9  # Akne Karşıtı Bakım Serumu
    elif has_spots:
        serum_id = 28  # Traneksamik Asit Serumu
    elif has_redness:
        serum_id = 11  # Hassas Cilt Serumu
    else:
        serum_id = 1  # Hyaluronik Asit Serumu (nem desteği)

    p_serum = _get_product(db, serum_id)
    if p_serum:
        morning_steps.append(_make_step(2, "serum", p_serum, lang))

    # 3) Nemlendirici
    if skin_type in ("dry", "sensitive"):
        moisturizer_id = 8  # Atofeel Onarıcı Cilt Bakım Kremi
    else:
        moisturizer_id = 3  # Gündüz Kremi

    p_moist = _get_product(db, moisturizer_id)
    if p_moist:
        morning_steps.append(_make_step(3, "moisturizer", p_moist, lang))

    # 4) Güneş Koruyucu
    if skin_type in ("oily", "combination"):
        sunscreen_id = 7  # SPF 50+ (Karma & Yağlı)
    else:
        sunscreen_id = 15  # SPF 50+ (Kuru & Hassas)

    p_spf = _get_product(db, sunscreen_id)
    if p_spf:
        morning_steps.append(_make_step(4, "sunscreen", p_spf, lang))

    # -----------------------------
    # Akşam rutini
    # -----------------------------

    # 1) Temizleyici (aynı)
    if p_cleanser:
        night_steps.append(_make_step(1, "cleanser", p_cleanser, lang))

    # 2) Aktif / tedavi serumu
    if has_acne:
        night_serum_id = 20  # Bakuchiol Anti-Aging & Anti-Acne Serumu
    elif has_spots:
        night_serum_id = 28  # Traneksamik Asit Serumu
    elif has_redness:
        night_serum_id = 11  # Hassas Cilt Serumu
    else:
        night_serum_id = 25  # C Vitamini Serumu

    p_night_serum = _get_product(db, night_serum_id)
    if p_night_serum:
        night_steps.append(_make_step(2, "serum", p_night_serum, lang))

    # 3) Gece kremi / bariyer kremi
    if skin_type in ("dry", "sensitive"):
        night_moist_id = 27  # Bariyer Onarıcı Cilt Bakım Kremi
    else:
        night_moist_id = 26  # Gece Kremi

    p_night_moist = _get_product(db, night_moist_id)
    if p_night_moist:
        night_steps.append(_make_step(3, "moisturizer", p_night_moist, lang))

    # -------------------------------------------------
    # Açıklama metinleri – iki dünyayı birleştiren kısım
    # -------------------------------------------------
    intro = _make_intro(analysis, lang)
    skin_summary = _make_skin_summary(analysis, lang)
    lifestyle_tips = _make_lifestyle_tips(analysis, lang)
    morning_text = _make_morning_text(analysis, lang)
    night_text = _make_night_text(analysis, lang)
    weekly_text = _make_weekly_text(analysis, lang)

    # Sonuç – artık hem metinler hem ürün listeleri birlikte dönüyor
    return RecommendationResponse(
        skin_type=skin_type,
        problems=problems,
        intro=intro,
        skin_summary=skin_summary,
        lifestyle_tips=lifestyle_tips,
        daily_morning_text=morning_text,
        daily_night_text=night_text,
        weekly_routine=weekly_text,
        morning_routine=morning_steps,
        night_routine=night_steps,
    )
