import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Supabase bağlantı dizeniz (Connection String) için Ortam Değişkeni kullanın.
# Vercel'de bu değişkeni ayarladığınızda, kod otomatik olarak Supabase'e bağlanacaktır.
# Şifrenizin kod içinde görünmemesi için bu yöntem zorunludur.
SQLALCHEMY_DATABASE_URL = os.environ.get("DATABASE_URL")

# Engine oluştur
# PostgreSQL kullandığımız için SQLite'a özgü olan connect_args parametresini kaldırdık.
if not SQLALCHEMY_DATABASE_URL:
    # Ortam Değişkeni tanımlanmamışsa hata fırlatılır.
    raise ValueError("DATABASE_URL Ortam Değişkeni tanımlanmalıdır!")

# Supabase PostgreSQL bağlantısı (psycopg2 driver'ının requirements.txt'te olması zorunludur)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL
)

# Session oluşturucu
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Tüm modellerin miras alacağı Base sınıfı
Base = declarative_base()
