"""
Apps routes for managing Frappe applications
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.core.database import get_db
from app.models.user import User
from app.models.app import App, AppType
from app.api.routes.auth import get_current_user

router = APIRouter()


class AppCreate(BaseModel):
    """App creation model"""
    name: str
    app_type: AppType
    description: Optional[str] = None
    frappe_version: Optional[str] = None
    erpnext_version: Optional[str] = None
    custom_apps: List[str] = []
    config: Dict[str, Any] = {}


class AppUpdate(BaseModel):
    """App update model"""
    name: Optional[str] = None
    description: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    frappe_version: Optional[str] = None
    erpnext_version: Optional[str] = None
    custom_apps: Optional[List[str]] = None


class AppResponse(BaseModel):
    """App response model"""
    id: int
    name: str
    app_type: AppType
    description: Optional[str] = None
    config: Dict[str, Any] = {}
    frappe_version: Optional[str] = None
    erpnext_version: Optional[str] = None
    custom_apps: List[str] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/", response_model=AppResponse)
async def create_app(
    app_data: AppCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new Frappe app"""
    
    # Check if app name already exists
    existing_app = db.query(App).filter(App.name == app_data.name).first()
    if existing_app:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="App with this name already exists"
        )
    
    # Create new app
    app = App(
        name=app_data.name,
        app_type=app_data.app_type,
        description=app_data.description,
        frappe_version=app_data.frappe_version,
        erpnext_version=app_data.erpnext_version,
        custom_apps=app_data.custom_apps,
        config=app_data.config,
        owner_id=current_user.id
    )
    
    db.add(app)
    db.commit()
    db.refresh(app)
    
    return app


@router.get("/", response_model=List[AppResponse])
async def get_user_apps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """Get user's apps"""
    apps = db.query(App).filter(
        App.owner_id == current_user.id
    ).offset(offset).limit(limit).all()
    
    return apps


@router.get("/{app_id}", response_model=AppResponse)
async def get_app(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific app"""
    app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    return app


@router.put("/{app_id}", response_model=AppResponse)
async def update_app(
    app_id: int,
    app_data: AppUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update app"""
    app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    # Update fields
    if app_data.name is not None:
        app.name = app_data.name
    if app_data.description is not None:
        app.description = app_data.description
    if app_data.config is not None:
        app.config = app_data.config
    if app_data.frappe_version is not None:
        app.frappe_version = app_data.frappe_version
    if app_data.erpnext_version is not None:
        app.erpnext_version = app_data.erpnext_version
    if app_data.custom_apps is not None:
        app.custom_apps = app_data.custom_apps
    
    db.commit()
    db.refresh(app)
    
    return app


@router.delete("/{app_id}")
async def delete_app(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete app"""
    app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    db.delete(app)
    db.commit()
    
    return {"message": "App deleted successfully"}


@router.post("/{app_id}/clone")
async def clone_app(
    app_id: int,
    new_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clone an existing app"""
    original_app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not original_app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    # Check if new name already exists
    existing_app = db.query(App).filter(App.name == new_name).first()
    if existing_app:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="App with this name already exists"
        )
    
    # Create cloned app
    cloned_app = App(
        name=new_name,
        app_type=original_app.app_type,
        description=f"Cloned from {original_app.name}",
        frappe_version=original_app.frappe_version,
        erpnext_version=original_app.erpnext_version,
        custom_apps=original_app.custom_apps.copy(),
        config=original_app.config.copy(),
        owner_id=current_user.id
    )
    
    db.add(cloned_app)
    db.commit()
    db.refresh(cloned_app)
    
    return {"message": "App cloned successfully", "app_id": cloned_app.id}


@router.get("/{app_id}/config")
async def get_app_config(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get app configuration"""
    app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    return {
        "app_id": app.id,
        "name": app.name,
        "config": app.config,
        "frappe_version": app.frappe_version,
        "erpnext_version": app.erpnext_version,
        "custom_apps": app.custom_apps
    }


@router.put("/{app_id}/config")
async def update_app_config(
    app_id: int,
    config: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update app configuration"""
    app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    app.config = config
    db.commit()
    
    return {"message": "Configuration updated successfully"}
