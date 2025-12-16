from sqlalchemy import Column, Integer, String, Text, DECIMAL, Date, DateTime, Boolean
from sqlalchemy.sql import func
from .database import Base

class Product(Base):
    __tablename__ = "products"
    
    product_id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(150), nullable=False, index=True)
    product_description = Column(Text)
    product_price = Column(DECIMAL(10, 2), nullable=False)
    stock_in = Column(Integer, default=0)
    product_category = Column(String(100), nullable=False)
    supplier_name = Column(String(150))
    expiry_date = Column(Date)
    product_status = Column(String(50), default="Available")
    product_image = Column(String(255))
    offer = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())