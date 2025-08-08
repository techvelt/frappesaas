# Frappe AI SaaS Platform

A cloud-based SaaS platform that allows users to set up, customize, and manage their Frappe applications with AI assistance. This platform can be deployed on DigitalOcean and provides a modern web interface for managing Frappe apps, ERPNext, and other Frappe-based tools.

## Features

- **Multi-tenant Architecture**: Each user gets their own isolated Frappe environment
- **AI-Powered Customization**: AI assistant to help customize apps, workflows, and configurations
- **One-Click Deployment**: Automated deployment of Frappe apps to DigitalOcean droplets
- **Real-time Code Editing**: Live code editing with AI suggestions
- **App Marketplace**: Pre-built Frappe apps and ERPNext configurations
- **User Management**: Complete user authentication and authorization system
- **Monitoring & Analytics**: Built-in monitoring for all deployed instances

## Tech Stack

- **Backend**: Python Flask/FastAPI with Frappe Framework
- **Frontend**: React.js with TypeScript
- **Database**: PostgreSQL with Redis for caching
- **AI Integration**: OpenAI GPT-4 for code generation and customization
- **Deployment**: Docker containers with DigitalOcean App Platform
- **Monitoring**: Prometheus + Grafana

## Quick Start

### Prerequisites

- DigitalOcean account
- Docker installed locally
- Node.js 18+ and Python 3.9+

### Local Development

```bash
# Clone the repository
git clone <repository-url>
cd frappe-ai-saas

# Install dependencies
pip install -r requirements.txt
npm install

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Run the development server
python app.py
npm run dev
```

### Deployment to DigitalOcean

1. **Create DigitalOcean App Platform**
2. **Connect your repository**
3. **Configure environment variables**
4. **Deploy**

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Frontend  │    │   API Gateway   │    │   AI Service    │
│   (React/TS)    │◄──►│   (FastAPI)     │◄──►│   (OpenAI)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Mgmt     │    │   App Manager   │    │   Deployment    │
│   (Auth/ACL)    │    │   (Frappe)      │    │   (Docker)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │     Redis       │    │   Monitoring    │
│   (Database)    │    │   (Cache)       │    │   (Prometheus)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## API Documentation

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### App Management
- `GET /api/apps` - List user's apps
- `POST /api/apps` - Create new app
- `PUT /api/apps/{id}` - Update app configuration
- `DELETE /api/apps/{id}` - Delete app

### AI Customization
- `POST /api/ai/customize` - AI-powered app customization
- `POST /api/ai/generate-code` - Generate code with AI
- `POST /api/ai/optimize` - Optimize existing code

### Deployment
- `POST /api/deploy/{app_id}` - Deploy app to DigitalOcean
- `GET /api/deploy/status/{deployment_id}` - Check deployment status
- `POST /api/deploy/scale/{app_id}` - Scale app resources

## Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost/frappe_ai_saas
REDIS_URL=redis://localhost:6379

# AI Service
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4

# DigitalOcean
DIGITALOCEAN_API_TOKEN=your_do_token
DIGITALOCEAN_SPACES_KEY=your_spaces_key
DIGITALOCEAN_SPACES_SECRET=your_spaces_secret

# Security
SECRET_KEY=your_secret_key
JWT_SECRET=your_jwt_secret

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email
SMTP_PASSWORD=your_password
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details
