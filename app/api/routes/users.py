"""
Users routes for user management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.models.user import User
from app.api.routes.auth import get_current_user

router = APIRouter()


class UserUpdate(BaseModel):
    """User update model"""
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None


class UserResponse(BaseModel):
    """User response model"""
    id: int
    email: str
    username: str
    full_name: Optional[str] = None
    is_verified: bool
    is_superuser: bool
    last_login: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


@router.get("/profile", response_model=UserResponse)
async def get_user_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return current_user


@router.put("/profile", response_model=UserResponse)
async def update_user_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user profile"""
    
    # Update fields
    if user_data.full_name is not None:
        current_user.full_name = user_data.full_name
    if user_data.email is not None:
        # Check if email already exists
        existing_user = db.query(User).filter(
            User.email == user_data.email,
            User.id != current_user.id
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
        current_user.email = user_data.email
    
    db.commit()
    db.refresh(current_user)
    
    return current_user


@router.get("/stats")
async def get_user_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get user statistics"""
    from app.models.app import App
    from app.models.ai_session import AISession
    
    # Count user's apps
    app_count = db.query(App).filter(App.owner_id == current_user.id).count()
    
    # Count AI sessions
    ai_session_count = db.query(AISession).filter(AISession.user_id == current_user.id).count()
    
    # Count successful AI changes
    applied_changes_count = db.query(AISession).filter(
        AISession.user_id == current_user.id,
        AISession.applied_changes == True
    ).count()
    
    return {
        "total_apps": app_count,
        "total_ai_sessions": ai_session_count,
        "applied_changes": applied_changes_count,
        "success_rate": (applied_changes_count / ai_session_count * 100) if ai_session_count > 0 else 0
    }


@router.get("/apps/summary")
async def get_user_apps_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get summary of user's apps"""
    from app.models.app import App, AppType
    from app.models.app import AppDeployment, AppStatus
    
    # Get apps with deployment info
    apps = db.query(App).filter(App.owner_id == current_user.id).all()
    
    app_summaries = []
    for app in apps:
        # Get latest deployment
        latest_deployment = db.query(AppDeployment).filter(
            AppDeployment.app_id == app.id
        ).order_by(AppDeployment.created_at.desc()).first()
        
        app_summaries.append({
            "id": app.id,
            "name": app.name,
            "type": app.app_type.value,
            "description": app.description,
            "created_at": app.created_at,
            "latest_deployment": {
                "status": latest_deployment.status.value if latest_deployment else None,
                "url": latest_deployment.deployment_url if latest_deployment else None,
                "created_at": latest_deployment.created_at if latest_deployment else None
            } if latest_deployment else None
        })
    
    return {
        "apps": app_summaries,
        "total_apps": len(app_summaries)
    }


@router.get("/ai-sessions/summary")
async def get_user_ai_sessions_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """Get summary of user's AI sessions"""
    from app.models.ai_session import AISession
    
    # Get recent AI sessions
    sessions = db.query(AISession).filter(
        AISession.user_id == current_user.id
    ).order_by(AISession.created_at.desc()).limit(limit).all()
    
    session_summaries = []
    for session in sessions:
        session_summaries.append({
            "id": session.id,
            "type": session.session_type,
            "prompt": session.prompt[:100] + "..." if len(session.prompt) > 100 else session.prompt,
            "applied_changes": session.applied_changes,
            "tokens_used": session.tokens_used,
            "response_time": session.response_time,
            "created_at": session.created_at
        })
    
    return {
        "sessions": session_summaries,
        "total_sessions": len(session_summaries)
    }


@router.delete("/account")
async def delete_user_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete user account and all associated data"""
    from app.models.app import App
    from app.models.ai_session import AISession
    
    # Delete all user's AI sessions
    db.query(AISession).filter(AISession.user_id == current_user.id).delete()
    
    # Delete all user's apps (this will cascade to deployments)
    db.query(App).filter(App.owner_id == current_user.id).delete()
    
    # Delete user
    db.delete(current_user)
    db.commit()
    
    return {"message": "Account deleted successfully"}


@router.post("/verify-email")
async def verify_email(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send email verification"""
    # In a real implementation, this would send a verification email
    # For now, we'll just mark the user as verified
    current_user.is_verified = True
    db.commit()
    
    return {"message": "Email verification sent"}


@router.get("/billing")
async def get_user_billing(current_user: User = Depends(get_current_user)):
    """Get user billing information"""
    # This would integrate with a billing service
    return {
        "plan": "free",
        "usage": {
            "ai_sessions": 0,
            "deployments": 0,
            "storage": "0GB"
        },
        "limits": {
            "ai_sessions": 100,
            "deployments": 3,
            "storage": "10GB"
        }
    }
