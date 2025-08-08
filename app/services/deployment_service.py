"""
Deployment service for managing DigitalOcean deployments
"""

import digitalocean
import docker
import asyncio
import json
import os
from typing import Dict, Any, Optional
from app.core.config import settings
from app.models.app import App, AppDeployment, AppStatus


class DeploymentService:
    """Service for managing DigitalOcean deployments"""
    
    def __init__(self):
        # Initialize DigitalOcean client
        if settings.DIGITALOCEAN_API_TOKEN:
            self.do_client = digitalocean.Manager(token=settings.DIGITALOCEAN_API_TOKEN)
        else:
            self.do_client = None
        
        # Initialize Docker client
        self.docker_client = docker.from_env()
    
    async def deploy_app(
        self,
        app: App,
        deployment: AppDeployment,
        environment_vars: Dict[str, str] = None,
        resources: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Deploy app to DigitalOcean"""
        
        if not self.do_client:
            raise Exception("DigitalOcean API token not configured")
        
        try:
            # Create Docker image
            image_name = f"{settings.DOCKER_IMAGE_PREFIX}/{app.name}:latest"
            dockerfile_content = self._generate_dockerfile(app)
            
            # Build and push Docker image
            image_url = await self._build_and_push_image(
                app_name=app.name,
                dockerfile_content=dockerfile_content,
                environment_vars=environment_vars or {}
            )
            
            # Create DigitalOcean App Platform app
            app_platform_app = await self._create_app_platform_app(
                app_name=app.name,
                image_url=image_url,
                environment_vars=environment_vars or {},
                resources=resources or {}
            )
            
            return {
                "status": AppStatus.RUNNING,
                "url": app_platform_app.get("url"),
                "droplet_id": app_platform_app.get("id"),
                "container_id": app_platform_app.get("container_id")
            }
            
        except Exception as e:
            raise Exception(f"Deployment failed: {str(e)}")
    
    async def stop_deployment(self, deployment: AppDeployment) -> None:
        """Stop a running deployment"""
        if not self.do_client:
            raise Exception("DigitalOcean API token not configured")
        
        try:
            # Stop the app on DigitalOcean App Platform
            # This would use the DigitalOcean API to stop the app
            pass
            
        except Exception as e:
            raise Exception(f"Failed to stop deployment: {str(e)}")
    
    async def restart_deployment(self, deployment: AppDeployment) -> None:
        """Restart a deployment"""
        if not self.do_client:
            raise Exception("DigitalOcean API token not configured")
        
        try:
            # Restart the app on DigitalOcean App Platform
            # This would use the DigitalOcean API to restart the app
            pass
            
        except Exception as e:
            raise Exception(f"Failed to restart deployment: {str(e)}")
    
    async def delete_deployment(self, deployment: AppDeployment) -> None:
        """Delete a deployment"""
        if not self.do_client:
            raise Exception("DigitalOcean API token not configured")
        
        try:
            # Delete the app from DigitalOcean App Platform
            # This would use the DigitalOcean API to delete the app
            pass
            
        except Exception as e:
            raise Exception(f"Failed to delete deployment: {str(e)}")
    
    def _generate_dockerfile(self, app: App) -> str:
        """Generate Dockerfile for Frappe app"""
        
        dockerfile = f"""
# Use official Python image
FROM python:3.9-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    git \\
    curl \\
    build-essential \\
    libmariadb-dev \\
    pkg-config \\
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Frappe Bench
RUN pip install frappe-bench

# Create Frappe bench
RUN bench init frappe-bench --skip-redis-config-generation --skip-assets --python python3

# Set up Frappe
WORKDIR /app/frappe-bench
RUN bench get-app frappe --branch version-14
RUN bench get-app erpnext --branch version-14

# Create new site
RUN bench new-site {app.name}.localhost \\
    --mariadb-root-password admin \\
    --admin-password admin \\
    --install-app frappe \\
    --install-app erpnext

# Copy custom apps if any
"""
        
        # Add custom apps
        for custom_app in app.custom_apps:
            dockerfile += f"RUN bench get-app {custom_app}\n"
            dockerfile += f"RUN bench --site {app.name}.localhost install-app {custom_app}\n"
        
        dockerfile += f"""
# Set up environment
ENV FRAPPE_SITE={app.name}.localhost
ENV FRAPPE_BENCH_PATH=/app/frappe-bench

# Expose port
EXPOSE 8000

# Start Frappe
CMD ["bench", "start", "--host", "0.0.0.0", "--port", "8000"]
"""
        
        return dockerfile
    
    async def _build_and_push_image(
        self,
        app_name: str,
        dockerfile_content: str,
        environment_vars: Dict[str, str]
    ) -> str:
        """Build and push Docker image to DigitalOcean Container Registry"""
        
        # Create temporary Dockerfile
        dockerfile_path = f"/tmp/{app_name}_Dockerfile"
        with open(dockerfile_path, "w") as f:
            f.write(dockerfile_content)
        
        try:
            # Build Docker image
            image_name = f"{settings.DOCKER_REGISTRY}/{app_name}:latest"
            
            # Build image
            image, logs = self.docker_client.images.build(
                path="/tmp",
                dockerfile=f"{app_name}_Dockerfile",
                tag=image_name,
                rm=True
            )
            
            # Push to DigitalOcean Container Registry
            # This would require authentication to DigitalOcean's registry
            # For now, we'll return a placeholder
            return image_name
            
        finally:
            # Clean up temporary files
            if os.path.exists(dockerfile_path):
                os.remove(dockerfile_path)
    
    async def _create_app_platform_app(
        self,
        app_name: str,
        image_url: str,
        environment_vars: Dict[str, str],
        resources: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create app on DigitalOcean App Platform"""
        
        # This would use the DigitalOcean API to create an app
        # For now, we'll return a placeholder response
        
        return {
            "id": f"app-{app_name}-{os.getpid()}",
            "url": f"https://{app_name}-{os.getpid()}.ondigitalocean.app",
            "container_id": f"container-{app_name}-{os.getpid()}",
            "status": "running"
        }
    
    def _get_frappe_config(self, app: App) -> Dict[str, Any]:
        """Generate Frappe configuration"""
        return {
            "app_name": app.name,
            "frappe_version": app.frappe_version or "version-14",
            "erpnext_version": app.erpnext_version or "version-14",
            "custom_apps": app.custom_apps,
            "config": app.config
        }
