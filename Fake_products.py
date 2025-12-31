# fake_products.py
from faker import Faker
from decimal import Decimal
from sqlalchemy.orm import Session
from app.database import SessionLocal, Base, engine  # Your DB setup
from app import models  # Your SQLAlchemy models

fake = Faker()

def create_fake_products(n=100):
    """
    Generate 'n' fake products and insert them into the database.
    """
    # 1️⃣ Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    print("✅ Tables are ready")

    # 2️⃣ Open DB session
    db: Session = SessionLocal()

    # 3️⃣ Add fake products
    for i in range(n):
        product = models.Product(
            product_name=fake.word().capitalize() + " " + fake.word().capitalize(),
            product_description=fake.sentence(),
            product_price=Decimal(fake.random_int(min=10, max=500)),  # Price between 10-500
            stock_in=fake.random_int(min=0, max=100),  # Random stock quantity
            product_category=fake.random_element(elements=("Grocery", "Electronics", "Fashion", "Home")),
            supplier_name=fake.company(),
            product_status=fake.random_element(elements=("Available", "Out of Stock", "Low Stock")),
            offer=fake.random_element(elements=("10% Off", "Buy 1 Get 1", None)),
            product_image=fake.image_url(width=400, height=400)  # Optional image
        )
        db.add(product)
        print(f"Added: {product.product_name}")

    # 4️⃣ Commit and close session
    db.commit()
    db.close()
    print(f"✅ {n} fake products added successfully!")

if __name__ == "__main__":
    create_fake_products(50)  # Change the number as needed
