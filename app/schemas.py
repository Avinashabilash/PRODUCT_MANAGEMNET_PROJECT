from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from decimal import Decimal

class ProductBase(BaseModel):
    product_name: str = Field(..., max_length=150)
    product_description: Optional[str] = None
    product_price: Decimal = Field(..., ge=0)
    stock_in: int = Field(0, ge=0)
    product_category: str = Field(..., max_length=100)
    supplier_name: Optional[str] = Field(None, max_length=150)
    expiry_date: Optional[date] = None
    product_status: str = Field("Available", max_length=50)
    product_image: Optional[str] = Field(None, max_length=255)
    offer: Optional[str] = Field(None, max_length=50)

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    product_name: Optional[str] = Field(None, max_length=150)
    product_description: Optional[str] = None
    product_price: Optional[Decimal] = Field(None, ge=0)
    stock_in: Optional[int] = Field(None, ge=0)
    product_category: Optional[str] = Field(None, max_length=100)
    supplier_name: Optional[str] = Field(None, max_length=150)
    expiry_date: Optional[date] = None
    product_status: Optional[str] = Field(None, max_length=50)
    product_image: Optional[str] = Field(None, max_length=255)
    offer: Optional[str] = Field(None, max_length=50)

class ProductResponse(ProductBase):
    product_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ProductSearch(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None