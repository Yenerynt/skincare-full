import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Önce ortam değişkeninden DATABASE_URL'i okumayı dene
SQLALCHEMY_DATABASE_URL = os.environ.get("DATABASE_URL")

# Eğer tanımlı değilse (lokal geliştirme ortamı için) SQLite'a fallback yap
if not SQLALCHEMY_DATABASE_URL:
    # skincare-app/api klasöründen çalışıyorsun, bu yüzden aynı klasördeki skincare.db dosyasını kullanır
    SQLALCHEMY_DATABASE_URL = "sqlite:///skincare.db"

# Engine oluştur
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Session oluşturucu
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Tüm modellerin miras alacağı Base sınıfı
Base = declarative_base()
