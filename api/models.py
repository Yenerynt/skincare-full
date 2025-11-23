from sqlalchemy import Column, Integer, String, Text
from database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    # --- MULTILINGUAL PRODUCT NAME ---
    name_tr = Column(String(255), nullable=True)
    name_en = Column(String(255), nullable=True)
    name_az = Column(String(255), nullable=True)
    name_ru = Column(String(255), nullable=True)

    # (Eski tek dilli alan, artık kullanılmıyor ama silmiyoruz)
    name = Column(String(255), nullable=True)

    brand = Column(String(255), nullable=True)

    # --- MULTILINGUAL PRODUCT TYPE ---
    type_tr = Column(String(255), nullable=True)
    type_en = Column(String(255), nullable=True)
    type_az = Column(String(255), nullable=True)
    type_ru = Column(String(255), nullable=True)

    # Eski product_type alanı (cleanser, serum…)
    product_type = Column(String(50), nullable=True)

    skin_types = Column(String(255), nullable=True)
    problems = Column(String(255), nullable=True)

    use_time = Column(String(50), nullable=True)   # morning, night, both
    url = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
