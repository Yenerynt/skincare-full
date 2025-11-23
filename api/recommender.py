from typing import List, Optional
from sqlalchemy.orm import Session

from models import Product
from schemas import AnalysisResult, RecommendationResponse, RoutineStep, ProductOut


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


def _get_product(db: Session, pid: int) -> Optional[Product]:
    return db.query(Product).filter(Product.id == pid).first()


def _make_step(step_no: int, step_type: str, p: Product, lang: str) -> RoutineStep:
    return RoutineStep(
        step=step_no,
        type=step_type,
        product=ProductOut(
            id=p.id,
            name=_translated_name(p, lang),
            url=p.url or "",
            product_type=p.product_type,
        ),
    )


def recommend_products(
    db: Session,
    analysis: AnalysisResult,
    lang: str = "tr",
) -> RecommendationResponse:
    """
    Render ortamında da garanti çalışacak basit ama işe yarar bir öneri motoru.

    - Sadece ürün ID'lerini ve cilt tipi / problemleri kullanıyor.
    - Veritabanında skin_types, problems, use_time gibi alanlar boş olsa bile
      rutin oluşturabiliyor.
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
        morning_steps.append(_make_step(1, "Temizleyici", p_cleanser, lang))

    # 2) Serum
    serum_id = None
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
        morning_steps.append(_make_step(2, "Serum", p_serum, lang))

    # 3) Nemlendirici
    if skin_type in ("dry", "sensitive"):
        moisturizer_id = 8  # Atofeel Onarıcı Cilt Bakım Kremi
    else:
        moisturizer_id = 3  # Gündüz Kremi

    p_moist = _get_product(db, moisturizer_id)
    if p_moist:
        morning_steps.append(_make_step(3, "Nemlendirici", p_moist, lang))

    # 4) Güneş Koruyucu
    if skin_type in ("oily", "combination"):
        sunscreen_id = 7  # SPF 50+ (Karma & Yağlı)
    else:
        sunscreen_id = 15  # SPF 50+ (Kuru & Hassas)

    p_spf = _get_product(db, sunscreen_id)
    if p_spf:
        morning_steps.append(_make_step(4, "Güneş Koruyucu", p_spf, lang))

    # -----------------------------
    # Akşam rutini
    # -----------------------------

    # 1) Temizleyici (aynı)
    if p_cleanser:
        night_steps.append(_make_step(1, "Temizleyici", p_cleanser, lang))

    # 2) Aktif / tedavi serumu
    night_serum_id = None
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
        night_steps.append(_make_step(2, "Serum", p_night_serum, lang))

    # 3) Gece kremi / bariyer kremi
    if skin_type in ("dry", "sensitive"):
        night_moist_id = 27  # Bariyer Onarıcı Cilt Bakım Kremi
    else:
        night_moist_id = 26  # Gece Kremi

    p_night_moist = _get_product(db, night_moist_id)
    if p_night_moist:
        night_steps.append(_make_step(3, "Nemlendirici", p_night_moist, lang))

    # Sonuç
    return RecommendationResponse(
        skin_type=skin_type,
        problems=problems,
        morning_routine=morning_steps,
        night_routine=night_steps,
    )
