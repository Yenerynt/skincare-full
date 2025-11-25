from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import sqlite3
import csv

from database import Base, engine, SessionLocal
from models import Product
from schemas import (
    AnalysisResult,
    PlanRequest,
    RecommendationResponse,
)
from recommender import recommend_products

from locales.i18n import normalize_lang
from locales.ip_lang import detect_lang_from_ip

# İKLİM SERVİSİ
from climate_service import get_location_climate_sentence


# ---------------------------
# DATABASE INIT
# ---------------------------
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Skincare AI Backend", version="0.9.0")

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
    forced = request.headers.get("x-lang")
    if forced:
        lang = normalize_lang(forced)
    else:
        lang = await detect_lang_from_ip(request)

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
    if token != INIT_TOKEN:
        raise HTTPException(status_code=403, detail="Not allowed")

    Base.metadata.create_all(bind=engine)
    conn = sqlite3.connect("skincare.db")
    cursor = conn.cursor()

    try:
        with open("multilang_products.csv", "r", encoding="utf-8") as f:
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
                        url          = excluded.url
                    """,
                    (
                        pid,
                        row["name_tr"], row["name_en"], row["name_az"], row["name_ru"],
                        row["type_tr"], row["type_en"], row["type_az"], row["type_ru"],
                        product_type,
                        "", "", None,
                        url,
                        None,
                    ),
                )
                count += 1

        conn.commit()
        return {"status": "ok", "imported": count}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()


# ============================================================
#  PLAN API – FINAL VERSION (unified response)
# ============================================================

@app.post("/api/plan", response_model=RecommendationResponse)
async def create_plan(
    plan: PlanRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    lang = request.state.lang

    # Analiz
    analysis = AnalysisResult(
        skin_type=plan.skin_type,
        problems=plan.problems,
        severity=None,
    )

    # Ürün + metin önerilerinin tamamı recommender içinde üretiliyor
    rec = recommend_products(db, analysis, lang=lang)

    # İklim cümlesi varsa lifestyle_tips’e ekleyelim
    climate_notes = await get_location_climate_sentence(
        city=plan.city,
        country=plan.country,
        lang=lang,
    )
    if climate_notes:
        rec.lifestyle_tips = rec.lifestyle_tips + "\n\n" + climate_notes

    return rec
