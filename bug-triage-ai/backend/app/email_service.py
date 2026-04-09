import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Optional
from jinja2 import Template
from datetime import datetime
from app import config

logger = logging.getLogger(__name__)


EMAIL_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 800px; margin: 0 auto; padding: 20px; }
        .header { background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }
        .content { margin: 20px 0; }
        .severity-critical { background: #e74c3c; color: white; padding: 5px 10px; border-radius: 3px; }
        .severity-medium { background: #f39c12; color: white; padding: 5px 10px; border-radius: 3px; }
        .severity-low { background: #27ae60; color: white; padding: 5px 10px; border-radius: 3px; }
        .two-column { display: flex; gap: 20px; margin-top: 20px; }
        .column { flex: 1; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
        .fix-plan { background: #ecf0f1; }
        .issue { background: #fadbd8; }
        .footer { text-align: center; color: #7f8c8d; margin-top: 20px; font-size: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>Bug Triage Alert</h2>
            <p>New security issue detected in your repository</p>
        </div>
        
        <div class="content">
            <p><strong>Repository:</strong> {{ repository }}</p>
            <p><strong>Commit:</strong> {{ commit_id }}</p>
            <p><strong>Severity:</strong> <span class="severity-{{ severity }}">{{ severity|upper }}</span></p>
            <p><strong>File:</strong> {{ file_name }}</p>
        </div>
        
        <div class="two-column">
            <div class="column fix-plan">
                <h3>Fix Plan</h3>
                <p><strong>Root Cause:</strong> {{ root_cause }}</p>
                <p><strong>Estimated Effort:</strong> {{ estimated_effort }}</p>
                <h4>Steps:</h4>
                <ol>
                    {% for step in fix_steps %}
                    <li>{{ step }}</li>
                    {% endfor %}
                </ol>
            </div>
            
            <div class="column issue">
                <h3>Detected Issue</h3>
                <p>{{ issue_description }}</p>
            </div>
        </div>
        
        <div class="footer">
            <p>Automated Bug Triage AI Agent</p>
            <p>Generated on {{ timestamp }}</p>
        </div>
    </div>
</body>
</html>
"""


CLEAN_COMMIT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 800px; margin: 0 auto; padding: 20px; }
        .header { background: #27ae60; color: white; padding: 20px; border-radius: 5px; }
        .content { margin: 20px 0; }
        .success-box { background: #d5f4e6; border: 2px solid #27ae60; border-radius: 5px; padding: 20px; text-align: center; }
        .footer { text-align: center; color: #7f8c8d; margin-top: 20px; font-size: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>Commit Analysis Complete</h2>
            <p>No issues detected in this commit</p>
        </div>
        
        <div class="content">
            <div class="success-box">
                <h3>All Clear!</h3>
                <p>No security issues or bugs were found in this commit.</p>
            </div>
            
            <p><strong>Repository:</strong> {{ repository }}</p>
            <p><strong>Commit ID:</strong> {{ commit_id }}</p>
            <p><strong>Files Analyzed:</strong> {{ files_analyzed }}</p>
        </div>
        
        <div class="footer">
            <p>Automated Bug Triage AI Agent</p>
            <p>Generated on {{ timestamp }}</p>
        </div>
    </div>
</body>
</html>
"""


def send_email(
    to_email: str,
    subject: str,
    html_content: str
) -> bool:
    smtp_email = config.get_smtp_email()
    smtp_password = config.get_smtp_password()
    
    if not smtp_email or not smtp_password:
        logger.warning("SMTP not configured, skipping email")
        return False
    
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = smtp_email
        msg['To'] = to_email
        
        part = MIMEText(html_content, 'html')
        msg.attach(part)
        
        port = config.get_smtp_port()
        with smtplib.SMTP(config.get_smtp_host(), port) as server:
            if port != 25:
                server.starttls()
            server.login(smtp_email, smtp_password)
            server.send_message(msg)
        
        logger.info(f"Email sent successfully to {to_email}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False


async def send_bug_alert(
    to_email: str,
    repository: str,
    commit_id: str,
    file_name: str,
    severity: str,
    issue_description: str,
    root_cause: str,
    fix_steps: List[str],
    estimated_effort: str
) -> bool:
    template = Template(EMAIL_TEMPLATE)
    html_content = template.render(
        repository=repository,
        commit_id=commit_id,
        file_name=file_name,
        severity=severity,
        issue_description=issue_description,
        root_cause=root_cause,
        fix_steps=fix_steps,
        estimated_effort=estimated_effort,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    
    subject = f"[{severity.upper()}] Bug Triage Alert - {repository}"
    
    return send_email(to_email, subject, html_content)


async def send_clean_commit_email(
    to_email: str,
    repository: str,
    commit_id: str,
    files_analyzed: int
) -> bool:
    template = Template(CLEAN_COMMIT_TEMPLATE)
    html_content = template.render(
        repository=repository,
        commit_id=commit_id,
        files_analyzed=files_analyzed,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    
    subject = f"[Clean] Commit Analysis - {repository}"
    
    return send_email(to_email, subject, html_content)