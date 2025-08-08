#!/bin/bash

# Frappe AI SaaS Platform Deployment Script for DigitalOcean
# This script deploys the application to DigitalOcean App Platform

set -e

echo "🚀 Deploying Frappe AI SaaS Platform to DigitalOcean..."

# Check if required environment variables are set
if [ -z "$DIGITALOCEAN_API_TOKEN" ]; then
    echo "❌ Error: DIGITALOCEAN_API_TOKEN environment variable is required"
    exit 1
fi

if [ -z "$DATABASE_URL" ]; then
    echo "❌ Error: DATABASE_URL environment variable is required"
    exit 1
fi

# Build the Docker image
echo "📦 Building Docker image..."
docker build -t frappe-ai-saas:latest .

# Tag the image for DigitalOcean Container Registry
echo "🏷️  Tagging image for DigitalOcean Container Registry..."
docker tag frappe-ai-saas:latest registry.digitalocean.com/frappe-ai-saas/frappe-ai-saas:latest

# Push to DigitalOcean Container Registry
echo "⬆️  Pushing image to DigitalOcean Container Registry..."
docker push registry.digitalocean.com/frappe-ai-saas/frappe-ai-saas:latest

# Create DigitalOcean App Platform app
echo "🌐 Creating DigitalOcean App Platform app..."

# Create app.yaml for DigitalOcean App Platform
cat > app.yaml << EOF
name: frappe-ai-saas
services:
- name: frappe-ai-saas-api
  source_dir: /
  github:
    repo: your-username/frappe-ai-saas
    branch: main
  run_command: uvicorn app.main:app --host 0.0.0.0 --port 8000
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: DATABASE_URL
    value: ${DATABASE_URL}
  - key: REDIS_URL
    value: ${REDIS_URL}
  - key: OPENAI_API_KEY
    value: ${OPENAI_API_KEY}
  - key: DIGITALOCEAN_API_TOKEN
    value: ${DIGITALOCEAN_API_TOKEN}
  - key: SECRET_KEY
    value: ${SECRET_KEY}
  - key: JWT_SECRET
    value: ${JWT_SECRET}
databases:
- name: frappe-ai-saas-db
  engine: PG
  version: "12"
  size: db-s-1vcpu-1gb
EOF

# Deploy to DigitalOcean App Platform
echo "🚀 Deploying to DigitalOcean App Platform..."
doctl apps create --spec app.yaml

echo "✅ Deployment completed successfully!"
echo "🌐 Your app should be available at: https://frappe-ai-saas-xxxxx.ondigitalocean.app"
echo ""
echo "📊 To monitor your deployment:"
echo "   doctl apps list"
echo "   doctl apps logs <app-id>"
