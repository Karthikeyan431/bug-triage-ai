import os
from typing import Optional
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)


def get_groq_key() -> str:
    return os.getenv("GROQ_API_KEY", "")


def get_database_url() -> str:
    return os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/bugtriage")


def get_smtp_host() -> str:
    return os.getenv("SMTP_HOST", "smtp.gmail.com")


def get_smtp_port() -> int:
    return int(os.getenv("SMTP_PORT", "587"))


def get_smtp_email() -> str:
    return os.getenv("SMTP_EMAIL", "")


def get_smtp_password() -> str:
    return os.getenv("SMTP_PASSWORD", "")


def get_github_secret() -> str:
    return os.getenv("GITHUB_WEBHOOK_SECRET", "")


def get_server_port() -> int:
    return int(os.getenv("SERVER_PORT", "8000"))


def get_alert_email() -> str:
    return os.getenv("ALERT_EMAIL", "hariragavendra305@gmail.com")


def get_github_token() -> str:
    return os.getenv("GITHUB_TOKEN", "")