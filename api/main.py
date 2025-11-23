from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import sqlite3
import csv
import os
import sys

# PROJE KÖKÜNÜ PYTHON PATH'İNE EKLE (../)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from database import Base, engine, SessionLocal
from models import Product
from schemas import (
    AnalysisResult,
    PlanRequest,
    PlanReport,
)
from recommender import recommend_products

from locales.i18n import t, normalize_lang
from locales.ip_lang import detect_lang_from_ip



# ---------------------------
# DATABASE INIT
# ---------------------------
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Skincare AI Backend", version="0.7.2")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------
# LANGUAGE MIDDLEWARE
# ---------------------------
@app.middleware("http")
async def language_middleware(request: Request, call_next):
    """
    - Eğer header'da x-lang varsa onu kullanır (ör: tr, en, az, ru)
    - Yoksa IP'den dil tahmini yapar
    - Hata olursa 'en'e düşer
    """
    forced = request.headers.get("x-lang")
    try:
        if forced:
            lang = normalize_lang(forced)
        else:
            lang = await detect_lang_from_ip(request)
    except Exception:
        lang = "en"

    request.state.lang = lang
    response = await call_next(request)
    response.headers["Content-Language"] = lang
    return response


# ---------------------------
# DB SESSION
# ---------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------
# ROOT
# ---------------------------
@app.get("/")
def root():
    return {"status": "ok"}


# ============================================================
#  ADMIN INIT PRODUCT IMPORT — CSV → SQLite
# ============================================================

INIT_TOKEN = "bernlab-secret-123"   # İstersen değiştirebilirsin


@app.get("/admin/init-products")
@app.post("/admin/init-products")
def init_products(token: str):
    """
    multilang_products.csv dosyasını okuyup veritabanına tüm ürünleri ekler/günceller.
    URL dahil tüm alanlar güncellenir.
    """
    if token != INIT_TOKEN:
        raise HTTPException(status_code=403, detail="Not allowed")

    # DB tablolarını garantiye al
    Base.metadata.create_all(bind=engine)

    # SQLite bağlantısı
    conn = sqlite3.connect("skincare.db")
    cursor = conn.cursor()

    try:
        # BOM'lu dosyalarda header sorunu yaşamamak için utf-8-sig
        with open("multilang_products.csv", "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)

            TYPE_MAP = {
                "Serum": "serum",
                "Cleanser": "cleanser",
                "Moisturizer": "moisturizer",
                "Sunscreen": "sunscreen",
                "Hair Care": "hair",
                "Body Care": "body",
            }

            count = 0
            for row in reader:
                pid = int(row["id"])
                product_type = TYPE_MAP.get(row["type_en"], None)
                url = (row.get("url") or "").strip() or None

                cursor.execute(
                    """
                    INSERT INTO products (
                        id,
                        name_tr, name_en, name_az, name_ru,
                        type_tr, type_en, type_az, type_ru,
                        product_type,
                        skin_types,
                        problems,
                        use_time,
                        url,
                        notes
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name_tr      = excluded.name_tr,
                        name_en      = excluded.name_en,
                        name_az      = excluded.name_az,
                        name_ru      = excluded.name_ru,
                        type_tr      = excluded.type_tr,
                        type_en      = excluded.type_en,
                        type_az      = excluded.type_az,
                        type_ru      = excluded.type_ru,
                        product_type = excluded.product_type,
                        skin_types   = excluded.skin_types,
                        problems     = excluded.problems,
                        use_time     = excluded.use_time,
                        url          = excluded.url,
                        notes        = excluded.notes
                    """,
                    (
                        pid,
                        row["name_tr"], row["name_en"], row["name_az"], row["name_ru"],
                        row["type_tr"], row["type_en"], row["type_az"], row["type_ru"],
                        product_type,
                        "",    # skin_types (şimdilik boş)
                        "",    # problems   (şimdilik boş)
                        None,  # use_time
                        url,
                        None,  # notes
                    ),
                )
                count += 1

        conn.commit()
        return {"status": "ok", "imported": count}

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()


# ============================================================
#  PLAN API – LABEL LOCALIZATION
# ============================================================

def localize_labels(lang: str, plan: PlanRequest):
    """
    intro / skin_summary içinde görünen gender, cilt tipi,
    problemler ve hedefler için kullanıcıya gösterilecek metni hazırlar.
    (recommender yine ham İngilizce key'leri kullanmaya devam ediyor.)
    """
    gender_txt = plan.gender or ""
    skin_txt = plan.skin_type or ""
    problems_list = plan.problems or []
    goals_list = plan.goals or []

    if lang == "tr":
        gender_map = {
            "female": "kadın",
            "male": "erkek",
            "other": "diğer",
        }
        skin_map = {
            "normal": "normal",
            "dry": "kuru",
            "oily": "yağlı",
            "combination": "karma",
            "sensitive": "hassas",
        }
        problem_map = {
            "acne": "akne / sivilce",
            "blackheads": "siyah nokta",
            "redness": "kızarıklık",
            "dryness": "kuruluk / pullanma",
            "spots": "leke",
            "pores": "gözenek problemi",
        }
        goal_map = {
            "hydration": "daha nemli bir cilt",
            "antiaging": "anti-aging / ince çizgiler",
            "brightening": "leke açma / daha aydınlık görünüm",
            "acne_control": "akne kontrolü",
            "pore_refining": "gözenek sıkılaştırma",
        }

        gender_txt = gender_map.get(plan.gender, gender_txt)
        skin_txt = skin_map.get(plan.skin_type, skin_txt)
        problems_list = [problem_map.get(p, p) for p in problems_list]
        goals_list = [goal_map.get(g, g) for g in goals_list]

    # Diğer diller için şimdilik İngilizce key’ler olduğu gibi kalsın
    return gender_txt, skin_txt, problems_list, goals_list


@app.post("/api/plan", response_model=PlanReport)
async def create_plan(
    plan: PlanRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    lang = request.state.lang

    # Rapor metninde kullanılacak ETİKETLERİ lokalize et
    gender_txt, skin_txt, problems_list, goals_list = localize_labels(lang, plan)

    # Analiz – recommender hâlâ ham key'lerle çalışıyor
    analysis = AnalysisResult(
        skin_type=plan.skin_type,
        problems=plan.problems,
        severity=None,
    )

    # Ürün önerileri
    rec = recommend_products(db, analysis, lang=lang)

    # intro: gender / skin_type lokalize
    intro = t(
        lang,
        "intro",
        name=plan.name,
        age=plan.age,
        gender=gender_txt,
        skin_type=skin_txt,
        city=plan.city or "",
        country=plan.country or "",
        email=plan.email or "",
    )

    # skin_summary: skin_type + problems + goals lokalize
    skin_summary = t(
        lang,
        "skin_summary",
        skin_type=skin_txt,
        problems=", ".join(problems_list),
        goals=", ".join(goals_list),
    )

    lifestyle_tips = t(
        lang,
        "lifestyle_tips",
        lifestyle=plan.lifestyle or "",
    )

    return PlanReport(
        intro=intro,
        skin_summary=skin_summary,
        lifestyle_tips=lifestyle_tips,
        daily_morning_text=t(lang, "daily_morning_text"),
        daily_night_text=t(lang, "daily_night_text"),
        weekly_routine=t(lang, "weekly_routine"),
        products=rec,
    )
