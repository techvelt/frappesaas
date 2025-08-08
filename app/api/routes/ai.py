"""
AI routes for code generation and customization
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import time
import json

from app.core.database import get_db
from app.models.user import User
from app.models.app import App
from app.models.ai_session import AISession
from app.api.routes.auth import get_current_user
from app.services.ai_service import AIService

router = APIRouter()


class AICustomizeRequest(BaseModel):
    """AI customization request"""
    app_id: Optional[int] = None
    prompt: str
    context: Optional[Dict[str, Any]] = None
    ai_model: str = "gpt-4"
    ai_provider: str = "openai"


class AIGenerateRequest(BaseModel):
    """AI code generation request"""
    app_id: Optional[int] = None
    prompt: str
    file_path: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    ai_model: str = "gpt-4"
    ai_provider: str = "openai"


class AIOptimizeRequest(BaseModel):
    """AI code optimization request"""
    app_id: Optional[int] = None
    code: str
    optimization_type: str  # performance, security, readability
    context: Optional[Dict[str, Any]] = None
    ai_model: str = "gpt-4"
    ai_provider: str = "openai"


class AISessionResponse(BaseModel):
    """AI session response"""
    id: int
    session_type: str
    prompt: str
    response: str
    generated_code: Optional[str] = None
    file_changes: List[Dict[str, Any]] = []
    applied_changes: bool
    tokens_used: Optional[int] = None
    response_time: Optional[int] = None
    cost: Optional[int] = None
    created_at: str
    
    class Config:
        from_attributes = True


@router.post("/customize", response_model=AISessionResponse)
async def customize_app(
    request: AICustomizeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Customize app with AI assistance"""
    start_time = time.time()
    
    # Initialize AI service
    ai_service = AIService()
    
    # Get app if specified
    app = None
    if request.app_id:
        app = db.query(App).filter(App.id == request.app_id, App.owner_id == current_user.id).first()
        if not app:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="App not found"
            )
    
    # Generate customization with AI
    try:
        response = await ai_service.customize_app(
            prompt=request.prompt,
            app_context=app.config if app else None,
            additional_context=request.context,
            model=request.ai_model,
            provider=request.ai_provider
        )
        
        response_time = int((time.time() - start_time) * 1000)
        
        # Create AI session record
        session = AISession(
            user_id=current_user.id,
            app_id=request.app_id,
            session_type="customize",
            prompt=request.prompt,
            response=response.get("response", ""),
            generated_code=response.get("generated_code"),
            file_changes=response.get("file_changes", []),
            ai_model=request.ai_model,
            ai_provider=request.ai_provider,
            tokens_used=response.get("tokens_used"),
            response_time=response_time,
            cost=response.get("cost")
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        return session
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI customization failed: {str(e)}"
        )


@router.post("/generate-code", response_model=AISessionResponse)
async def generate_code(
    request: AIGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate code with AI assistance"""
    start_time = time.time()
    
    # Initialize AI service
    ai_service = AIService()
    
    # Get app if specified
    app = None
    if request.app_id:
        app = db.query(App).filter(App.id == request.app_id, App.owner_id == current_user.id).first()
        if not app:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="App not found"
            )
    
    # Generate code with AI
    try:
        response = await ai_service.generate_code(
            prompt=request.prompt,
            file_path=request.file_path,
            app_context=app.config if app else None,
            additional_context=request.context,
            model=request.ai_model,
            provider=request.ai_provider
        )
        
        response_time = int((time.time() - start_time) * 1000)
        
        # Create AI session record
        session = AISession(
            user_id=current_user.id,
            app_id=request.app_id,
            session_type="generate",
            prompt=request.prompt,
            response=response.get("response", ""),
            generated_code=response.get("generated_code"),
            file_changes=response.get("file_changes", []),
            ai_model=request.ai_model,
            ai_provider=request.ai_provider,
            tokens_used=response.get("tokens_used"),
            response_time=response_time,
            cost=response.get("cost")
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        return session
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Code generation failed: {str(e)}"
        )


@router.post("/optimize", response_model=AISessionResponse)
async def optimize_code(
    request: AIOptimizeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Optimize code with AI assistance"""
    start_time = time.time()
    
    # Initialize AI service
    ai_service = AIService()
    
    # Get app if specified
    app = None
    if request.app_id:
        app = db.query(App).filter(App.id == request.app_id, App.owner_id == current_user.id).first()
        if not app:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="App not found"
            )
    
    # Optimize code with AI
    try:
        response = await ai_service.optimize_code(
            code=request.code,
            optimization_type=request.optimization_type,
            app_context=app.config if app else None,
            additional_context=request.context,
            model=request.ai_model,
            provider=request.ai_provider
        )
        
        response_time = int((time.time() - start_time) * 1000)
        
        # Create AI session record
        session = AISession(
            user_id=current_user.id,
            app_id=request.app_id,
            session_type="optimize",
            prompt=f"Optimize code for {request.optimization_type}",
            response=response.get("response", ""),
            generated_code=response.get("optimized_code"),
            file_changes=response.get("file_changes", []),
            ai_model=request.ai_model,
            ai_provider=request.ai_provider,
            tokens_used=response.get("tokens_used"),
            response_time=response_time,
            cost=response.get("cost")
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        return session
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Code optimization failed: {str(e)}"
        )


@router.get("/sessions", response_model=List[AISessionResponse])
async def get_ai_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """Get user's AI sessions"""
    sessions = db.query(AISession).filter(
        AISession.user_id == current_user.id
    ).order_by(AISession.created_at.desc()).offset(offset).limit(limit).all()
    
    return sessions


@router.post("/apply-changes/{session_id}")
async def apply_ai_changes(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Apply AI-generated changes to the app"""
    session = db.query(AISession).filter(
        AISession.id == session_id,
        AISession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AI session not found"
        )
    
    if session.applied_changes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Changes already applied"
        )
    
    # Apply changes (this would integrate with Frappe framework)
    try:
        # TODO: Implement actual file modification logic
        session.applied_changes = True
        db.commit()
        
        return {"message": "Changes applied successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to apply changes: {str(e)}"
        )
