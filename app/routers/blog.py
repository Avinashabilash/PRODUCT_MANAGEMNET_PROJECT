from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from .. import models
from ..database import get_db

router = APIRouter(prefix="/blog", tags=["blog"])
templates = Jinja2Templates(directory="templates")

# In-memory blog posts for demonstration
# In a real application, you would use a database like the products
blog_posts = [
    {
        "id": 1,
        "title": "Introduction to Product Management",
        "slug": "introduction-to-product-management",
        "content": "Product management is a crucial function in any business that creates and sells products. It involves planning, forecasting, production, and marketing of a product at all stages of the product lifecycle.",
        "author": "John Doe",
        "category": "Product Management",
        "published_date": "2024-01-15",
        "read_time": "5 min",
        "tags": ["product", "management", "basics"],
        "image_url": "https://images.unsplash.com/photo-1552664730-d307ca884978?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 2,
        "title": "Best Practices for Inventory Management",
        "slug": "best-practices-for-inventory-management",
        "content": "Effective inventory management helps businesses maintain optimal stock levels, reduce costs, and improve customer satisfaction. Learn about ABC analysis, JIT, and safety stock strategies.",
        "author": "Jane Smith",
        "category": "Inventory",
        "published_date": "2024-01-10",
        "read_time": "8 min",
        "tags": ["inventory", "management", "best-practices"],
        "image_url": "https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 3,
        "title": "Supplier Relationship Management",
        "slug": "supplier-relationship-management",
        "content": "Building strong relationships with suppliers is key to ensuring quality, timely delivery, and competitive pricing. Discover strategies for effective supplier management.",
        "author": "Robert Johnson",
        "category": "Suppliers",
        "published_date": "2024-01-05",
        "read_time": "6 min",
        "tags": ["suppliers", "relationships", "procurement"],
        "image_url": "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
    }
]

@router.get("/", response_class=HTMLResponse)
def blog_list(request: Request):
    """Display list of blog posts"""
    context = {
        "request": request,
        "posts": blog_posts,
        "categories": ["All", "Product Management", "Inventory", "Suppliers", "Technology"]
    }
    return templates.TemplateResponse("blog_list.html", context)

@router.get("/{slug}", response_class=HTMLResponse)
def blog_post(request: Request, slug: str):
    """Display single blog post"""
    post = next((p for p in blog_posts if p["slug"] == slug), None)
    
    if not post:
        raise HTTPException(status_code=404, detail="Blog post not found")
    
    # Get related posts (same category)
    related_posts = [p for p in blog_posts if p["category"] == post["category"] and p["id"] != post["id"]]
    
    context = {
        "request": request,
        "post": post,
        "related_posts": related_posts[:3]
    }
    return templates.TemplateResponse("blog_post.html", context)

@router.get("/category/{category}", response_class=HTMLResponse)
def blog_category(request: Request, category: str):
    """Display blog posts by category"""
    if category.lower() == "all":
        filtered_posts = blog_posts
    else:
        filtered_posts = [p for p in blog_posts if p["category"].lower() == category.lower()]
    
    context = {
        "request": request,
        "posts": filtered_posts,
        "selected_category": category
    }
    return templates.TemplateResponse("blog_list.html", context)

@router.post("/create")
def create_blog_post(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    author: str = Form(...),
    category: str = Form(...),
    db: Session = Depends(get_db)
):
    """Create new blog post (simplified version)"""
    new_post = {
        "id": len(blog_posts) + 1,
        "title": title,
        "slug": title.lower().replace(" ", "-"),
        "content": content,
        "author": author,
        "category": category,
        "published_date": datetime.now().strftime("%Y-%m-%d"),
        "read_time": f"{len(content.split()) // 200 + 1} min",
        "tags": [],
        "image_url": "https://images.unsplash.com/photo-1499750310107-5fef28a66643?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
    }
    
    blog_posts.append(new_post)
    return RedirectResponse(url=f"/blog/{new_post['slug']}", status_code=303)