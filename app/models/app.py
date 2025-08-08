"""
App and AppDeployment models for managing Frappe applications
"""

from sqlalchemy import Column, String, Text, Integer, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
import enum
from app.models.base import BaseModel


class AppStatus(enum.Enum):
    """App deployment status"""
    PENDING = "pending"
    BUILDING = "building"
    RUNNING = "running"
    FAILED = "failed"
    STOPPED = "stopped"


class AppType(enum.Enum):
    """App types"""
    FRAPPE = "frappe"
    ERPNEXT = "erpnext"
    CUSTOM = "custom"


class App(BaseModel):
    """App model for Frappe applications"""
    __tablename__ = "apps"
    
    name = Column(String, unique=True, index=True, nullable=False)
    app_type = Column(Enum(AppType), nullable=False)
    description = Column(Text)
    config = Column(JSON, default={})
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Frappe specific fields
    frappe_version = Column(String)
    erpnext_version = Column(String)
    custom_apps = Column(JSON, default=[])
    
    # Relationships
    owner = relationship("User", back_populates="apps")
    deployments = relationship("AppDeployment", back_populates="app")
    
    def __repr__(self):
        return f"<App(id={self.id}, name={self.name}, type={self.app_type})>"


class AppDeployment(BaseModel):
    """App deployment model"""
    __tablename__ = "app_deployments"
    
    app_id = Column(Integer, ForeignKey("apps.id"), nullable=False)
    status = Column(Enum(AppStatus), default=AppStatus.PENDING)
    deployment_url = Column(String)
    droplet_id = Column(String)  # DigitalOcean droplet ID
    container_id = Column(String)  # Docker container ID
    
    # Configuration
    environment_vars = Column(JSON, default={})
    resources = Column(JSON, default={})  # CPU, memory, storage
    
    # Logs and monitoring
    logs = Column(Text)
    metrics = Column(JSON, default={})
    
    # Relationships
    app = relationship("App", back_populates="deployments")
    
    def __repr__(self):
        return f"<AppDeployment(id={self.id}, app_id={self.app_id}, status={self.status})>"
