from fastapi import APIRouter, Depends, HTTPException, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional
import os
import shutil
from datetime import date as date_type

from ..database import get_db
from ..crud import crud
from ..schemas import schemas
from ..models import models

router = APIRouter(prefix="/products", tags=["products"])
templates = Jinja2Templates(directory="templates")

# Image upload configuration
UPLOAD_DIR = "static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/", response_class=HTMLResponse)
def product_dashboard(
    request: Request,
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Display product list table with search and filters"""
    products = crud.get_products(db)
    categories = [cat[0] for cat in crud.get_categories(db)]
    
    # Apply filters if provided
    if search or category or status:
        search_params = schemas.ProductSearch(
            name=search,
            category=category,
            status=status
        )
        products = crud.search_products(db, search_params)
    
    context = {
        "request": request,
        "products": products,
        "categories": categories,
        "search_query": search or "",
        "selected_category": category or "",
        "selected_status": status or ""
    }
    return templates.TemplateResponse("product_dashboard.html", context)

@router.get("/create", response_class=HTMLResponse)
def new_product_page(request: Request):
    """Display empty product creation form"""
    context = {
        "request": request,
        "categories": ["Bakery", "Dairy", "Electronics", "Clothing", "Groceries", "Beverages"],
        "statuses": ["Available", "Out of Stock", "Low Stock", "Discontinued"]
    }
    return templates.TemplateResponse("product_form.html", context)

@router.post("/", response_class=RedirectResponse)
async def create_product(
    request: Request,
    product_name: str = Form(...),
    product_description: Optional[str] = Form(None),
    product_price: float = Form(...),
    stock_in: int = Form(0),
    product_category: str = Form(...),
    supplier_name: Optional[str] = Form(None),
    expiry_date: Optional[date_type] = Form(None),
    product_status: str = Form("Available"),
    offer: Optional[str] = Form(None),
    product_image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """Create new product from form data"""
    # Handle image upload
    image_path = None
    if product_image and product_image.filename:
        file_extension = product_image.filename.split(".")[-1]
        filename = f"{product_name.replace(' ', '_')}_{hash(product_name)}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(product_image.file, buffer)
        
        image_path = f"/static/uploads/{filename}"
    
    # Create product
    product_data = schemas.ProductCreate(
        product_name=product_name,
        product_description=product_description,
        product_price=product_price,
        stock_in=stock_in,
        product_category=product_category,
        supplier_name=supplier_name,
        expiry_date=expiry_date,
        product_status=product_status,
        product_image=image_path,
        offer=offer
    )
    
    crud.create_product(db, product_data)
    return RedirectResponse(url="/products", status_code=303)

@router.get("/search")
def search_products_api(
    search_params: schemas.ProductSearch = Depends(),
    db: Session = Depends(get_db)
):
    """API endpoint for product search"""
    products = crud.search_products(db, search_params)
    return products

@router.get("/{product_id}", response_class=HTMLResponse)
def edit_product_page(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db)
):
    """Display edit form pre-filled with product data"""
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    context = {
        "request": request,
        "product": product,
        "categories": ["Bakery", "Dairy", "Electronics", "Clothing", "Groceries", "Beverages"],
        "statuses": ["Available", "Out of Stock", "Low Stock", "Discontinued"]
    }
    return templates.TemplateResponse("product_detail.html", context)

@router.put("/{product_id}")
def update_product_api(
    product_id: int,
    product_update: schemas.ProductUpdate,
    db: Session = Depends(get_db)
):
    """Update all product fields"""
    product = crud.update_product(db, product_id, product_update)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.patch("/{product_id}")
def patch_product_api(
    product_id: int,
    product_update: schemas.ProductUpdate,
    db: Session = Depends(get_db)
):
    """Update selected product fields"""
    product = crud.update_product(db, product_id, product_update)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.delete("/{product_id}")
def delete_product_api(
    product_id: int,
    db: Session = Depends(get_db)
):
    """Delete product"""
    product = crud.delete_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

@router.post("/{product_id}/image")
async def upload_product_image(
    product_id: int,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload product image"""
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    file_extension = image.filename.split(".")[-1]
    filename = f"product_{product_id}_{hash(product.product_name)}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    image_path = f"/static/uploads/{filename}"
    updated_product = crud.update_product_image(db, product_id, image_path)
    
    return {"image_path": image_path, "product": updated_product}