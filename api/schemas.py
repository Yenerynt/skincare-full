from typing import List, Optional, Dict
from pydantic import BaseModel, EmailStr


# ---------------------------------------------------------
# Girdi modelleri
# ---------------------------------------------------------

class AnalysisResult(BaseModel):
    skin_type: str
    problems: List[str]
    severity: Optional[Dict[str, str]] = None


class PlanRequest(BaseModel):
    name: str
    age: int
    gender: str
    skin_type: str
    problems: List[str] = []
    goals: List[str] = []
    lifestyle: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None


# ---------------------------------------------------------
# Ürün – rutin modelleri
# ---------------------------------------------------------

class ProductOut(BaseModel):
    id: int
    name: str
    url: str
    product_type: Optional[str] = None


class RoutineStep(BaseModel):
    step: int
    type: str
    product: ProductOut


# ---------------------------------------------------------
# Nihai birleşik rapor modeli (Hem metinler hem ürünler)
# ---------------------------------------------------------

class RecommendationResponse(BaseModel):
    # Eski alanlar
    skin_type: str
    problems: List[str]

    # Yeni metin blokları (eski rapordan)
    intro: str
    skin_summary: str
    lifestyle_tips: str
    daily_morning_text: str
    daily_night_text: str
    weekly_routine: str

    # Yeni ürün adımları
    morning_routine: List[RoutineStep]
    night_routine: List[RoutineStep]
