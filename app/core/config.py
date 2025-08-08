"""
Configuration settings for Frappe AI SaaS Platform
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Frappe AI SaaS Platform"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    JWT_SECRET: str = "your-jwt-secret-change-this-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost/frappe_ai_saas"
    REDIS_URL: str = "redis://localhost:6379"
    
    # AI Services
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-3-sonnet-20240229"
    
    # DigitalOcean
    DIGITALOCEAN_API_TOKEN: Optional[str] = None
    DIGITALOCEAN_SPACES_KEY: Optional[str] = None
    DIGITALOCEAN_SPACES_SECRET: Optional[str] = None
    DIGITALOCEAN_REGION: str = "nyc3"
    
    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_TLS: bool = True
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Frappe Settings
    FRAPPE_BENCH_PATH: str = "/opt/frappe-bench"
    FRAPPE_APPS_PATH: str = "/opt/frappe-bench/apps"
    
    # Deployment
    DOCKER_REGISTRY: str = "registry.digitalocean.com"
    DOCKER_IMAGE_PREFIX: str = "frappe-ai-saas"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()
