"""
Deployment routes for managing DigitalOcean deployments
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.core.database import get_db
from app.models.user import User
from app.models.app import App, AppDeployment, AppStatus
from app.api.routes.auth import get_current_user
from app.services.deployment_service import DeploymentService

router = APIRouter()


class DeploymentCreate(BaseModel):
    """Deployment creation model"""
    app_id: int
    environment_vars: Dict[str, str] = {}
    resources: Dict[str, Any] = {
        "cpu": "1",
        "memory": "1GB",
        "storage": "10GB"
    }


class DeploymentResponse(BaseModel):
    """Deployment response model"""
    id: int
    app_id: int
    status: AppStatus
    deployment_url: Optional[str] = None
    droplet_id: Optional[str] = None
    container_id: Optional[str] = None
    environment_vars: Dict[str, str] = {}
    resources: Dict[str, Any] = {}
    logs: Optional[str] = None
    metrics: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/{app_id}", response_model=DeploymentResponse)
async def deploy_app(
    app_id: int,
    deployment_data: DeploymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deploy app to DigitalOcean"""
    
    # Verify app ownership
    app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    # Initialize deployment service
    deployment_service = DeploymentService()
    
    try:
        # Create deployment record
        deployment = AppDeployment(
            app_id=app_id,
            status=AppStatus.PENDING,
            environment_vars=deployment_data.environment_vars,
            resources=deployment_data.resources
        )
        
        db.add(deployment)
        db.commit()
        db.refresh(deployment)
        
        # Start deployment process (async)
        # In a real implementation, this would be handled by a background task
        deployment_result = await deployment_service.deploy_app(
            app=app,
            deployment=deployment,
            environment_vars=deployment_data.environment_vars,
            resources=deployment_data.resources
        )
        
        # Update deployment with results
        deployment.status = deployment_result.get("status", AppStatus.BUILDING)
        deployment.deployment_url = deployment_result.get("url")
        deployment.droplet_id = deployment_result.get("droplet_id")
        deployment.container_id = deployment_result.get("container_id")
        
        db.commit()
        db.refresh(deployment)
        
        return deployment
        
    except Exception as e:
        # Update deployment status to failed
        deployment.status = AppStatus.FAILED
        deployment.logs = str(e)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Deployment failed: {str(e)}"
        )


@router.get("/{deployment_id}/status", response_model=DeploymentResponse)
async def get_deployment_status(
    deployment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get deployment status"""
    deployment = db.query(AppDeployment).join(App).filter(
        AppDeployment.id == deployment_id,
        App.owner_id == current_user.id
    ).first()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    return deployment


@router.get("/app/{app_id}/deployments", response_model=List[DeploymentResponse])
async def get_app_deployments(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """Get all deployments for an app"""
    # Verify app ownership
    app = db.query(App).filter(
        App.id == app_id,
        App.owner_id == current_user.id
    ).first()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="App not found"
        )
    
    deployments = db.query(AppDeployment).filter(
        AppDeployment.app_id == app_id
    ).order_by(AppDeployment.created_at.desc()).offset(offset).limit(limit).all()
    
    return deployments


@router.post("/{deployment_id}/stop")
async def stop_deployment(
    deployment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Stop a running deployment"""
    deployment = db.query(AppDeployment).join(App).filter(
        AppDeployment.id == deployment_id,
        App.owner_id == current_user.id
    ).first()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    if deployment.status != AppStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deployment is not running"
        )
    
    # Initialize deployment service
    deployment_service = DeploymentService()
    
    try:
        # Stop deployment
        await deployment_service.stop_deployment(deployment)
        
        # Update status
        deployment.status = AppStatus.STOPPED
        db.commit()
        
        return {"message": "Deployment stopped successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stop deployment: {str(e)}"
        )


@router.post("/{deployment_id}/restart")
async def restart_deployment(
    deployment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Restart a deployment"""
    deployment = db.query(AppDeployment).join(App).filter(
        AppDeployment.id == deployment_id,
        App.owner_id == current_user.id
    ).first()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    # Initialize deployment service
    deployment_service = DeploymentService()
    
    try:
        # Restart deployment
        await deployment_service.restart_deployment(deployment)
        
        # Update status
        deployment.status = AppStatus.BUILDING
        db.commit()
        
        return {"message": "Deployment restart initiated"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to restart deployment: {str(e)}"
        )


@router.delete("/{deployment_id}")
async def delete_deployment(
    deployment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a deployment"""
    deployment = db.query(AppDeployment).join(App).filter(
        AppDeployment.id == deployment_id,
        App.owner_id == current_user.id
    ).first()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    # Initialize deployment service
    deployment_service = DeploymentService()
    
    try:
        # Delete deployment from DigitalOcean
        await deployment_service.delete_deployment(deployment)
        
        # Delete from database
        db.delete(deployment)
        db.commit()
        
        return {"message": "Deployment deleted successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete deployment: {str(e)}"
        )


@router.get("/{deployment_id}/logs")
async def get_deployment_logs(
    deployment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get deployment logs"""
    deployment = db.query(AppDeployment).join(App).filter(
        AppDeployment.id == deployment_id,
        App.owner_id == current_user.id
    ).first()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    return {
        "deployment_id": deployment.id,
        "logs": deployment.logs or "No logs available"
    }


@router.get("/{deployment_id}/metrics")
async def get_deployment_metrics(
    deployment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get deployment metrics"""
    deployment = db.query(AppDeployment).join(App).filter(
        AppDeployment.id == deployment_id,
        App.owner_id == current_user.id
    ).first()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    return {
        "deployment_id": deployment.id,
        "metrics": deployment.metrics or {}
    }
