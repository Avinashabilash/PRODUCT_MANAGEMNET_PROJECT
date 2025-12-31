from sqlalchemy import or_, and_
from typing import List, Optional
from sqlalchemy.orm import Session
from . import models, schemas   
from datetime import datetime

def get_product(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.product_id == product_id).first()

def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Product).offset(skip).limit(limit).all()

def create_product(db: Session, product: schemas.ProductCreate):
    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: int, product_update: schemas.ProductUpdate):
    db_product = get_product(db, product_id)
    if db_product:
        update_data = product_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_product, key, value)
        db.commit()
        db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: int):
    db_product = get_product(db, product_id)
    if db_product:
        db.delete(db_product)
        db.commit()
    return db_product

def update_product_patch(db: Session, product_id: int, product_update: schemas.ProductUpdate):
    db_product = get_product(db, product_id)
    if not db_product:
        return None

    update_data = product_update.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_product, key, value)

    db.commit()
    db.refresh(db_product)
    return db_product

def search_products(
    db: Session, 
    search_params: schemas.ProductSearch,
    skip: int = 0, 
    limit: int = 100
):
    query = db.query(models.Product)
    
    if search_params.name:
        query = query.filter(models.Product.product_name.ilike(f"%{search_params.name}%"))
    
    if search_params.category:
        query = query.filter(models.Product.product_category == search_params.category)
    
    if search_params.status:
        query = query.filter(models.Product.product_status == search_params.status)
    
    if search_params.min_price:
        query = query.filter(models.Product.product_price >= search_params.min_price)
    
    if search_params.max_price:
        query = query.filter(models.Product.product_price <= search_params.max_price)
    
    return query.offset(skip).limit(limit).all()

def get_categories(db: Session):
    return db.query(models.Product.product_category).distinct().all()

def update_product_status_based_on_stock(db: Session, product_id: int):
    product = get_product(db, product_id)
    if product:
        if product.stock_in <= 0:
            product.product_status = "Out of Stock"
        elif product.stock_in < 10:
            product.product_status = "Low Stock"
        else:
            product.product_status = "Available"
        db.commit()
        db.refresh(product)
    return product

def update_product_image(db: Session, product_id: int, image_path: str):
    db_product = get_product(db, product_id)
    if db_product:
        db_product.product_image = image_path
        db.commit()
        db.refresh(db_product)
    return db_product