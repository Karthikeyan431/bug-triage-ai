import logging
import json
from typing import Dict, Any, Optional
from datetime import datetime


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def sanitize_string(s: str, max_length: int = 1000) -> str:
    if not s:
        return ""
    sanitized = s[:max_length].replace('\x00', '')
    return sanitized


def parse_json_safe(json_str: str) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return None


def format_timestamp(dt: Optional[datetime] = None) -> str:
    if dt is None:
        dt = datetime.now()
    return dt.isoformat()


def get_severity_color(severity: str) -> str:
    colors = {
        "critical": "#e74c3c",
        "medium": "#f39c12",
        "low": "#27ae60"
    }
    return colors.get(severity.lower(), "#95a5a6")


def truncate_text(text: str, max_length: int = 100) -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."