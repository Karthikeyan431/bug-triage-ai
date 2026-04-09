# Bug Triage AI Agent - Complete Setup Guide

## Prerequisites

1. **Python 3.10+** - Check: `python --version`
2. **Node.js 18+** - Check: `node --version`
3. **PostgreSQL 14+** - Check: `psql --version`
4. **Git** - Check: `git --version`

---

## Step 1: PostgreSQL Setup

### 1.1 Start PostgreSQL Service

**Windows (if installed via pgAdmin or installer):**
- Open pgAdmin or Services app
- Start the PostgreSQL service

**Windows (via command prompt):**
```cmd
net start postgresql-x64-16
```
(Replace with your version number)

**Linux/Mac:**
```bash
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 1.2 Create Database and User

**Windows (via psql command):**
```cmd
psql -U postgres -h localhost -p 5432
```

**Linux/Mac:**
```bash
sudo -u postgres psql
```

**Then run these commands in psql:**
```sql
CREATE DATABASE bugtriage;

-- Set a password for postgres user
ALTER USER postgres WITH PASSWORD 'your_secure_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE bugtriage TO postgres;

-- Exit
\q
```

---

## Step 2: Backend Setup

### 2.1 Navigate to Backend Directory
```cmd
cd bug-triage-ai\backend
```

### 2.2 Create Virtual Environment
```cmd
python -m venv venv
```

### 2.3 Activate Virtual Environment

**Windows CMD:**
```cmd
venv\Scripts\activate
```

**Windows PowerShell:**
```powershell
venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

You should see `(venv)` prefix in your terminal.

### 2.4 Install Dependencies
```cmd
pip install -r requirements.txt
```

### 2.5 Configure Environment Variables

Create a `.env` file in `backend/` folder:
```cmd
copy ..\.env.example .env
```

Edit `.env` file with your values:
```env
# Groq API - Get free key at https://console.groq.com
GROQ_API_KEY=your_groq_api_key_here

# Database - Update with your PostgreSQL credentials
DATABASE_URL=postgresql://postgres:your_secure_password@localhost:5432/bugtriage

# SMTP Email (Optional - for email alerts)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your_email@gmail.com
SMTP_PASSWORD=your_gmail_app_password

# Webhook Secret (generate a random string)
GITHUB_WEBHOOK_SECRET=mysecret123

# Server Port
SERVER_PORT=8000
```

### 2.6 Get Groq API Key (FREE)

1. Go to https://console.groq.com
2. Create account (free)
3. Click "Create API Key"
4. Copy the key and paste in `.env`

### 2.7 Run the Backend Server

```cmd
python main.py
```

You should see:
```
INFO:     Application startup complete
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open!**

---

## Step 3: Frontend Setup (New Terminal)

### 3.1 Navigate to Frontend Directory
```cmd
cd bug-triage-ai\frontend
```

### 3.2 Install Dependencies
```cmd
npm install
```

### 3.3 Create Environment File

Create `.env.local` file:
```cmd
echo NEXT_PUBLIC_API_URL=http://localhost:8000/api > .env.local
```

### 3.4 Start Development Server
```cmd
npm run dev
```

You should see:
```
ready - started server on http://localhost:3000
```

### 3.5 Open Dashboard

Open your browser and go to:
```
http://localhost:3000
```

---

## Step 4: Test the Application

### 4.1 Test the Backend Health

Open a new terminal:
```cmd
curl http://localhost:8000/health
```

Response:
```json
{"status":"healthy"}
```

### 4.2 Test GitHub Webhook Endpoint

```cmd
curl -X POST http://localhost:8000/api/github-webhook ^
  -H "Content-Type: application/json" ^
  -H "X-GitHub-Event: push" ^
  -d "{\"repository\":{\"full_name\":\"test/repo\"},\"commits\":[{\"id\":\"abc123def456\",\"author\":{\"name\":\"John Doe\",\"email\":\"john@example.com\"},\"message\":\"Test commit with SQL injection vulnerability\",\"added\":[\"test.py\"],\"modified\":[],\"removed\":[]}]}"
```

Response:
```json
{"status":"success","message":"Webhook processed"}
```

### 4.3 Verify Data in Dashboard

1. Open http://localhost:3000 in your browser
2. You should see:
   - Stats showing issues count
   - Recent commits in the table

### 4.4 Test Dashboard API Endpoints

```cmd
curl http://localhost:8000/api/stats
```

```cmd
curl http://localhost:8000/api/issues
```

```cmd
curl http://localhost:8000/api/commits
```

---

## Step 5: Test with Real Code (Optional)

### 5.1 Create a Vulnerable Python File

Create a file `test_vuln.py`:
```python
# Vulnerable code for testing
import sqlite3

user_input = input("Enter username: ")

# SQL Injection vulnerability
query = f"SELECT * FROM users WHERE username = '{user_input}'"

conn = sqlite3.connect('test.db')
cursor = conn.cursor()
cursor.execute(query)  # Vulnerable!
```

### 5.2 Scan with Bandit (if installed)

```cmd
pip install bandit
bandit -f json test_vuln.py
```

---

## Step 6: Setup GitHub Webhook (For Real Repos)

### 6.1 Expose Local Server to Internet

Use ngrok (free):
```cmd
ngrok http 8000
```

Copy the HTTPS URL provided (e.g., `https://abc123.ngrok.io`)

### 6.2 Configure GitHub Webhook

1. Go to your GitHub repository
2. Settings → Webhooks → Add webhook
3. Configure:
   - **Payload URL**: `https://your-ngrok-url/api/github-webhook`
   - **Content type**: `application/json`
   - **Secret**: `mysecret123` (from your .env)
   - **Events**: Select "Pushes"
4. Click "Add webhook"

### 6.3 Test by Pushing Code

Push any code to your repository and check the dashboard!

---

## Troubleshooting

### Error: "connection refused" to PostgreSQL
- Make sure PostgreSQL service is running
- Check database credentials in `.env`
- Try: `DATABASE_URL=postgresql://postgres:password@127.0.0.1:5432/bugtriage`

### Error: "GROQ_API_KEY not found"
- Make sure `.env` file is in `backend/` folder
- Restart backend after editing `.env`

### Error: "Module not found"
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

### Frontend shows "Loading..."
- Check backend is running on port 8000
- Check `.env.local` has correct API URL

---

## Quick Reference Commands

```cmd
# Backend
cd bug-triage-ai\backend
venv\Scripts\activate
python main.py

# Frontend (new terminal)
cd bug-triage-ai\frontend
npm run dev

# Test API
curl http://localhost:8000/health
curl http://localhost:8000/api/stats
```

---

## API Endpoints Reference

| URL | Method | Description |
|-----|--------|-------------|
| `http://localhost:8000/` | GET | API info |
| `http://localhost:8000/health` | GET | Health check |
| `http://localhost:8000/api/github-webhook` | POST | GitHub webhook |
| `http://localhost:8000/api/issues` | GET | All issues |
| `http://localhost:8000/api/issues/critical` | GET | Critical issues |
| `http://localhost:8000/api/stats` | GET | Dashboard stats |
| `http://localhost:8000/api/commits` | GET | All commits |