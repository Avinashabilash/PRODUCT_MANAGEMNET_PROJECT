from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn
import os

from .database import engine, get_db
from .models import *
from .routers import product, blog

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Management System", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(product.router)
app.include_router(blog.router)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page redirecting to products dashboard"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/products")

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Dashboard overview page"""
    context = {
        "request": request,
        "page_title": "Dashboard Overview",
        "stats": {
            "total_products": 45,
            "low_stock": 12,
            "out_of_stock": 3,
            "total_value": 12560.50,
            "categories": 6,
            "suppliers": 15
        }
    }
    return templates.TemplateResponse("dashboard.html", context)

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "product-management-system"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)