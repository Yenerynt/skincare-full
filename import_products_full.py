import csv
from models import Product, ProductType
from database import SessionLocal

db = SessionLocal()

with open("multilang_products.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        # 1) Product Type oluştur
        pt = db.query(ProductType).filter_by(name_tr=row["type_tr"]).first()
        if not pt:
            pt = ProductType(
                name_tr=row["type_tr"],
                name_en=row["type_en"],
                name_az=row["type_az"],
                name_ru=row["type_ru"],
            )
            db.add(pt)
            db.commit()
            db.refresh(pt)

        # 2) Product var mı kontrol et
        product = db.query(Product).filter_by(id=row["id"]).first()

        if not product:
            # YENİ ÜRÜN EKLE
            product = Product(
                id=row["id"],
                name_tr=row["name_tr"],
                name_en=row["name_en"],
                name_az=row["name_az"],
                name_ru=row["name_ru"],
                product_type_id=pt.id,
                url="",  # İstersen URL ekleyebilirsin
                skin_types="",    # Şimdilik boş
                problems="",      # Şimdilik boş
            )
            db.add(product)
        else:
            # VAR OLAN ÜRÜNÜ GÜNCELLE
            product.name_tr = row["name_tr"]
            product.name_en = row["name_en"]
            product.name_az = row["name_az"]
            product.name_ru = row["name_ru"]
            product.product_type_id = pt.id

        db.commit()

db.close()
print("Tüm ürünler başarıyla yüklendi!")
