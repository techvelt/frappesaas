"""
Main FastAPI application for Frappe AI SaaS Platform
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from dotenv import load_dotenv

from app.core.config import settings
from app.api.routes import auth, apps, ai, deploy, users
from app.core.database import engine
from app.models import base

# Load environment variables
load_dotenv()

# Create database tables
base.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Frappe AI SaaS Platform",
    description="A cloud-based SaaS platform for managing and customizing Frappe applications with AI assistance",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(apps.router, prefix="/api/apps", tags=["Apps"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI"])
app.include_router(deploy.router, prefix="/api/deploy", tags=["Deployment"])

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "frappe-ai-saas"}

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Frappe AI SaaS Platform",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
