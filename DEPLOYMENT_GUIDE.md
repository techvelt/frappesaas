# 🚀 DigitalOcean Deployment Guide

This guide will help you deploy the Frappe AI SaaS Platform to DigitalOcean.

## Prerequisites

1. **DigitalOcean Account** - Sign up at [digitalocean.com](https://digitalocean.com)
2. **API Token** - Generate from DigitalOcean dashboard
3. **GitHub Repository** - Push your code to GitHub

## Step 1: Prepare Your Environment

### 1.1 Install DigitalOcean CLI
```bash
brew install doctl
```

### 1.2 Authenticate with DigitalOcean
```bash
doctl auth init
# Enter your DigitalOcean API token when prompted
```

### 1.3 Set Environment Variables
Create a `.env` file with your configuration:

```bash
cp env.example .env
```

Edit `.env` with your actual values:
```bash
# Required for deployment
DIGITALOCEAN_API_TOKEN=your_actual_token_here
DATABASE_URL=postgresql://user:password@localhost/frappe_ai_saas
REDIS_URL=redis://localhost:6379

# AI Services (optional for testing)
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here

# Security (generate these)
SECRET_KEY=$(openssl rand -hex 32)
JWT_SECRET=$(openssl rand -hex 32)
```

## Step 2: Push to GitHub

### 2.1 Initialize Git Repository
```bash
git init
git add .
git commit -m "Initial commit: Frappe AI SaaS Platform"
```

### 2.2 Create GitHub Repository
1. Go to [github.com](https://github.com)
2. Create a new repository named `frappe-ai-saas`
3. Copy the repository URL

### 2.3 Push to GitHub
```bash
git remote add origin https://github.com/YOUR_USERNAME/frappe-ai-saas.git
git branch -M main
git push -u origin main
```

## Step 3: Deploy to DigitalOcean

### 3.1 Update app.yaml
Edit `app.yaml` and replace `your-username` with your actual GitHub username.

### 3.2 Deploy the Application
```bash
# Method 1: Using doctl CLI
doctl apps create --spec app.yaml

# Method 2: Using DigitalOcean Dashboard
# 1. Go to DigitalOcean App Platform
# 2. Click "Create App"
# 3. Connect your GitHub repository
# 4. Configure environment variables
# 5. Deploy
```

### 3.3 Alternative: Manual Deployment

If you prefer manual deployment:

1. **Create Database**
```bash
doctl databases create frappe-ai-saas-db --engine pg --version 12 --size db-s-1vcpu-1gb
```

2. **Create App Platform App**
```bash
doctl apps create --spec app.yaml
```

3. **Set Environment Variables**
```bash
# Get your app ID
doctl apps list

# Set environment variables
doctl apps update YOUR_APP_ID --set-env-vars DATABASE_URL=your_db_url,REDIS_URL=your_redis_url
```

## Step 4: Verify Deployment

### 4.1 Check App Status
```bash
doctl apps list
doctl apps get YOUR_APP_ID
```

### 4.2 Test the API
```bash
# Get your app URL
doctl apps get YOUR_APP_ID --format URL

# Test health endpoint
curl https://your-app-url.ondigitalocean.app/health
```

### 4.3 Monitor Logs
```bash
doctl apps logs YOUR_APP_ID
```

## Step 5: Configure Domain (Optional)

1. **Add Custom Domain**
```bash
doctl apps update YOUR_APP_ID --set-env-vars DOMAIN=your-domain.com
```

2. **Configure DNS**
   - Add CNAME record pointing to your app URL
   - Wait for DNS propagation

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify DATABASE_URL is correct
   - Check database is running
   - Ensure firewall allows connections

2. **Environment Variables Not Set**
   - Use `doctl apps update` to set variables
   - Check app logs for missing variables

3. **Build Failures**
   - Check requirements.txt is valid
   - Verify Python version compatibility
   - Review build logs

### Useful Commands

```bash
# List all apps
doctl apps list

# Get app details
doctl apps get YOUR_APP_ID

# View logs
doctl apps logs YOUR_APP_ID

# Update app
doctl apps update YOUR_APP_ID --spec app.yaml

# Delete app
doctl apps delete YOUR_APP_ID
```

## Cost Estimation

- **App Platform**: ~$5-12/month (basic-xxs instance)
- **Database**: ~$15/month (db-s-1vcpu-1gb)
- **Total**: ~$20-27/month

## Next Steps

1. **Set up monitoring** with DigitalOcean monitoring
2. **Configure backups** for your database
3. **Set up CI/CD** with GitHub Actions
4. **Add custom domain** and SSL certificate
5. **Scale resources** as needed

## Support

- [DigitalOcean Documentation](https://docs.digitalocean.com/)
- [App Platform Guide](https://docs.digitalocean.com/products/app-platform/)
- [doctl CLI Reference](https://docs.digitalocean.com/reference/doctl/)
