# Bug Triage AI Agent

Automated bug triage system that monitors GitHub commits, detects vulnerabilities using static analysis, classifies severity using Groq AI, and sends email alerts to developers.

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   GitHub    │────▶│  FastAPI     │────▶│  PostgreSQL │
│   Webhook   │     │  Backend     │     │  Database   │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │   Groq AI    │
                    │   (LLM)      │
                    └──────────────┘
                           │
                           ▼
                    ┌──────────────┐     ┌─────────────┐
                    │   Email      │────▶│  Developer  │
                    │   Service    │     │   Alerts    │
                    └──────────────┘     └─────────────┘
```

## Tech Stack

- **Backend**: FastAPI (Python)
- **AI**: LangGraph + LangChain + Groq API
- **Database**: PostgreSQL + SQLAlchemy
- **Static Analysis**: Semgrep, Bandit
- **Frontend**: Next.js + TailwindCSS
- **Email**: SMTP (Gmail)

## Prerequisites

1. **Python 3.10+**
2. **Node.js 18+**
3. **PostgreSQL 14+**
4. **Groq API Key**: Get one at https://console.groq.com

## Setup Instructions

### 1. PostgreSQL Setup

```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database
sudo -u postgres psql
CREATE DATABASE bugtriage;
CREATE USER postgres WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE bugtriage TO postgres;
```

### 2. Backend Setup

```bash
cd bug-triage-ai/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp ../.env.example .env
# Edit .env with your actual values

# Run the backend
python main.py
```

### 3. Frontend Setup

```bash
cd bug-triage-ai/frontend

# Install dependencies
npm install

# Create environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api" > .env.local

# Run development server
npm run dev
```

## Environment Variables

```env
# Groq API (Required)
GROQ_API_KEY=your_groq_api_key_here

# Database (Required)
DATABASE_URL=postgresql://postgres:password@localhost:5432/bugtriage

# SMTP Email (Optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# GitHub Webhook (Required for production)
GITHUB_WEBHOOK_SECRET=your_webhook_secret

# Server Port
SERVER_PORT=8000
```

### Getting Gmail App Password

1. Enable 2-Factor Authentication on your Google account
2. Go to Google Account > Security > App passwords
3. Create a new app password for "Mail"
4. Use this password in SMTP_PASSWORD

## GitHub Webhook Setup

1. Go to your GitHub repository
2. Settings > Webhooks > Add webhook
3. Configure:
   - **Payload URL**: `https://your-server.com/api/github-webhook`
   - **Content type**: `application/json`
   - **Secret**: Use same value as `GITHUB_WEBHOOK_SECRET`
   - **Events**: Select "Pushes"

## API Endpoints

### Dashboard API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/issues` | GET | Get all issues |
| `/api/issues/critical` | GET | Get critical issues |
| `/api/issues/medium` | GET | Get medium issues |
| `/api/issues/low` | GET | Get low issues |
| `/api/commits` | GET | Get all commits |
| `/api/stats` | GET | Get statistics |
| `/api/issues/{id}` | GET | Get specific issue |
| `/api/issues/{id}/status` | PUT | Update issue status |

### Webhook

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/github-webhook` | POST | Receive GitHub events |

## Testing

### Test Webhook

```bash
curl -X POST http://localhost:8000/api/github-webhook \
  -H "Content-Type: application/json" \
  -d '{
    "repository": {"full_name": "test/repo"},
    "commits": [{
      "id": "abc123",
      "author": {"name": "Test User", "email": "test@example.com"},
      "message": "Test commit",
      "added": ["test.py"],
      "modified": [],
      "removed": []
    }]
  }'
```

### Test Email

The email system will automatically send alerts when issues are detected. Check the dashboard for issues.

## Dashboard Features

- **Statistics Cards**: Total, Critical, Medium, Low issue counts
- **Recent Commits**: Latest commits with repository info
- **Severity Chart**: Visual breakdown of issues by severity
- **Issues Table**: Sortable table with all issues

## Project Structure

```
bug-triage-ai/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── config.py         # Configuration
│   │   ├── database.py        # Database setup
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── github_listener.py # Webhook handler
│   │   ├── analyzer.py        # Static analysis
│   │   ├── triage_agent.py   # AI triage pipeline
│   │   ├── severity_router.py# Severity routing
│   │   ├── fix_generator.py  # Fix plan generation
│   │   ├── email_service.py  # Email notifications
│   │   ├── dashboard_api.py  # Dashboard endpoints
│   │   └── utils.py          # Utility functions
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── pages/
│   │   ├── index.tsx         # Dashboard page
│   │   └── _app.tsx          # App wrapper
│   ├── styles/
│   │   └── globals.css       # Global styles
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── next.config.js
├── .github/
│   └── workflows/
│       └── bugscan.yml       # GitHub Actions
├── .env.example
└── README.md
```

## License

MIT