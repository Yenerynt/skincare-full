from typing import List, Optional, Dict
from pydantic import BaseModel, EmailStr


class AnalysisResult(BaseModel):
    skin_type: str
    problems: List[str]
    severity: Optional[Dict[str, str]] = None


class ProductOut(BaseModel):
    id: int
    name: str
    url: str
    product_type: Optional[str] = None


class RoutineStep(BaseModel):
    step: int
    type: str
    product: ProductOut


class RecommendationResponse(BaseModel):
    skin_type: str
    problems: List[str]
    morning_routine: List[RoutineStep]
    night_routine: List[RoutineStep]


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
    email: EmailStr             # ZORUNLU
    phone: Optional[str] = None # Opsiyonel


class PlanReport(BaseModel):
    intro: str
    skin_summary: str
    lifestyle_tips: str
    daily_morning_text: str
    daily_night_text: str
    weekly_routine: str
    products: RecommendationResponse
