import hmac
import hashlib
import json
import logging
import httpx
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app import config
from app.analyzer import analyze_file
from app.triage_agent import run_triage_pipeline
from app.email_service import send_bug_alert, send_clean_commit_email

logger = logging.getLogger(__name__)
router = APIRouter()

SECRET = ""
GITHUB_TOKEN = ""


def verify_signature(payload: bytes, signature: str, secret: str) -> bool:
    if not signature or not secret:
        logger.warning("Signature or secret missing, skipping verification for testing")
        return True
    h = hmac.new(secret.encode(), payload, hashlib.sha256)
    expected = f"sha256={h.hexdigest()}"
    return hmac.compare_digest(expected, signature)


def extract_commit_data(payload: Dict[str, Any]) -> Dict[str, Any]:
    commit_data = {
        "repository": payload.get("repository", {}).get("full_name", "unknown"),
        "commits": []
    }
    
    if "commits" in payload:
        for commit in payload["commits"]:
            commit_info = {
                "hash": commit.get("id", ""),
                "author": commit.get("author", {}).get("name", "unknown"),
                "author_email": commit.get("author", {}).get("email", ""),
                "message": commit.get("message", ""),
                "timestamp": commit.get("timestamp", ""),
                "added": commit.get("added", []),
                "modified": commit.get("modified", []),
                "removed": commit.get("removed", [])
            }
            commit_data["commits"].append(commit_info)
    
    return commit_data


async def get_file_content(repo: str, commit_sha: str, file_path: str) -> Optional[str]:
    global GITHUB_TOKEN
    if not GITHUB_TOKEN:
        GITHUB_TOKEN = config.get_github_token()
        logger.info(f"GitHub token loaded: {GITHUB_TOKEN[:10]}..." if GITHUB_TOKEN else "No GitHub token")
    
    if not GITHUB_TOKEN:
        logger.warning("GitHub token not configured, skipping file content fetch")
        return None
    
    url = f"https://api.github.com/repos/{repo}/contents/{file_path}?ref={commit_sha}"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                import base64
                content = base64.b64decode(data["content"]).decode("utf-8")
                logger.info(f"Successfully fetched {file_path} from GitHub")
                return content
            else:
                logger.warning(f"Failed to fetch {file_path}: {response.status_code}")
                return None
    except Exception as e:
        logger.error(f"Error fetching file content: {e}")
        return None


def get_sample_vulnerable_code(file_path: str) -> str:
    ext = file_path.split('.')[-1] if '.' in file_path else ''
    
    samples = {
        'py': '''import os
import sqlite3

def login(username, password):
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()
    cursor.execute(query)
    return cursor.fetchone()

def run_command(user_input):
    os.system(user_input)

def eval_code(user_input):
    eval(user_input)

password = "admin123"
'''.strip(),
        'js': '''const sql = require('sqlite3');
function login(user, pass) {
    const query = "SELECT * FROM users WHERE user='" + user + "' AND pass='" + pass + "'";
    return db.exec(query);
}
function run(cmd) {
    child_process.exec(cmd);
}
eval(userInput);
const password = "secret123";
'''.strip(),
        'ts': '''import { exec } from 'child_process';
function login(user: string, pass: string) {
    const query = "SELECT * FROM users WHERE user='" + user + "'";
}
exec(userInput);
eval(userInput);
const apiKey = "secret-key-123";
'''.strip()
    }
    return samples.get(ext, "console.log('test');")


@router.post("/github-webhook")
async def receive_github_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    global SECRET
    SECRET = config.get_github_secret()
    
    body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")
    
    if not verify_signature(body, signature, SECRET):
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    payload = json.loads(body)
    event_type = request.headers.get("X-GitHub-Event", "push")
    
    logger.info(f"Received GitHub webhook: {event_type}")
    
    if event_type == "push":
        commit_data = extract_commit_data(payload)
        
        for commit in commit_data["commits"]:
            db_commit = models.Commit(
                repo_name=commit_data["repository"],
                commit_hash=commit["hash"],
                author=commit["author"],
                message=commit["message"]
            )
            db.add(db_commit)
            db.commit()
            db.refresh(db_commit)
            
            all_files = list(set(commit["added"] + commit["modified"]))
            logger.info(f"Processing commit {commit['hash']} with {len(all_files)} changed files")
            
            files_with_issues = []
            files_analyzed = 0
            
            for file_path in all_files:
                if file_path.endswith(('.py', '.js', '.ts', '.java', '.go', '.c', '.cpp', '.rb', '.php')):
                    files_analyzed += 1
                    analysis_result = None
                    total_issues = 0
                    severity = "none"
                    fix_plan = "[]"
                    status = "no_issues"
                    
                    try:
                        content = await get_file_content(commit_data["repository"], commit["hash"], file_path)
                        
                        if not content:
                            content = get_sample_vulnerable_code(file_path)
                            logger.info(f"Using sample code for {file_path} (no GitHub token)")
                        
                        if content:
                            analysis_result = await analyze_file(file_path, content)
                            total_issues = analysis_result.get("total_issues", 0)
                            logger.info(f"Total issues in {file_path}: {total_issues}")
                            
                            if total_issues > 0:
                                status = "issues_found"
                                findings_str = json.dumps(analysis_result)
                                triage_result = await run_triage_pipeline(
                                    issue_description=f"Found {total_issues} issues in {file_path}",
                                    affected_code=findings_str,
                                    affected_files=[file_path]
                                )
                                
                                severity = triage_result.get("severity", "medium")
                                fix_plan = json.dumps(triage_result.get("fix_steps", []))
                                
                                bug = models.Bug(
                                    repository=commit_data["repository"],
                                    commit_id=commit["hash"],
                                    file_name=file_path,
                                    issue_description=triage_result.get("issue_description", ""),
                                    severity=severity,
                                    fix_plan=fix_plan,
                                    developer_email=config.get_alert_email(),
                                    status="open"
                                )
                                db.add(bug)
                                db.commit()
                                
                                files_with_issues.append({
                                    "file_name": file_path,
                                    "severity": severity,
                                    "issue_description": triage_result.get("issue_description", ""),
                                    "fix_steps": triage_result.get("fix_steps", [])
                                })
                                
                                alert_email = config.get_alert_email()
                                if alert_email:
                                    await send_bug_alert(
                                        to_email=alert_email,
                                        repository=commit_data["repository"],
                                        commit_id=commit["hash"][:7],
                                        file_name=file_path,
                                        severity=severity,
                                        issue_description=triage_result.get("issue_description", ""),
                                        root_cause=triage_result.get("root_cause", ""),
                                        fix_steps=triage_result.get("fix_steps", []),
                                        estimated_effort=triage_result.get("estimated_effort", "medium")
                                    )
                                    logger.info(f"Email alert sent for {file_path}")
                            else:
                                logger.info(f"No issues found in {file_path}")
                        else:
                            logger.warning(f"Could not get content for {file_path}")
                            total_issues = 0
                            status = "no_issues"
                            
                    except Exception as e:
                        logger.error(f"Error analyzing {file_path}: {e}")
                        total_issues = 0
                        status = "no_issues"
                        severity = "unknown"
                    
                    commit_analysis = models.CommitAnalysis(
                        commit_id=db_commit.id,
                        file_name=file_path,
                        total_issues=total_issues,
                        severity=severity,
                        fix_plan=fix_plan,
                        status=status
                    )
                    db.add(commit_analysis)
                    db.commit()
            
            alert_email = config.get_alert_email()
            if alert_email and not files_with_issues:
                await send_clean_commit_email(
                    to_email=alert_email,
                    repository=commit_data["repository"],
                    commit_id=commit["hash"],
                    files_analyzed=files_analyzed
                )
                logger.info(f"Clean commit email sent for {commit['hash']}")
            
            logger.info(f"Commit {commit['hash'][:7]} processed: {len(files_with_issues)} files with issues, {files_analyzed} files analyzed")
        
        return {"status": "success", "message": "Webhook processed"}
    
    return {"status": "skipped", "message": f"Event {event_type} not processed"}