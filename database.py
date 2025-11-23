from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Veritabanı bağlantı adresi (SQLite kullanıyoruz)
SQLALCHEMY_DATABASE_URL = "sqlite:///./skincare.db"

# Engine oluştur
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Session oluşturucu
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Tüm modellerin miras alacağı Base sınıfı
Base = declarative_base()
