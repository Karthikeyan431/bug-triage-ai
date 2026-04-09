import logging
from typing import Dict, Any
from app.triage_agent import run_triage_pipeline

logger = logging.getLogger(__name__)


def determine_severity(scan_results: Dict[str, Any]) -> str:
    findings = scan_results.get("findings", [])
    
    critical_patterns = [
        "sql injection", "xss", "command injection", "path traversal",
        "deserialize", "eval", "exec", "ssrf", "csrf", "bypass",
        "authentication", "authorization", "credential", "secret"
    ]
    
    medium_patterns = [
        "null pointer", "memory leak", "race condition", "deadlock",
        "infinite loop", "performance", "unhandled exception"
    ]
    
    for finding in findings:
        check_string = str(finding).lower()
        
        for pattern in critical_patterns:
            if pattern in check_string:
                return "critical"
        
        for pattern in medium_patterns:
            if pattern in check_string:
                return "medium"
    
    return "low"


async def process_severity_routing(scan_results: Dict[str, Any], commit_id: str) -> Dict[str, Any]:
    severity = determine_severity(scan_results)
    
    logger.info(f"Determined severity for commit {commit_id}: {severity}")
    
    return {
        "commit_id": commit_id,
        "severity": severity,
        "scan_results": scan_results
    }


async def run_ai_severity_classification(
    issue_description: str,
    affected_code: str,
    affected_files: list
) -> Dict[str, Any]:
    result = await run_triage_pipeline(
        issue_description=issue_description,
        affected_code=affected_code,
        affected_files=affected_files
    )
    
    return {
        "severity": result.get("severity", "medium"),
        "root_cause": result.get("root_cause", ""),
        "fix_steps": result.get("fix_steps", []),
        "estimated_effort": result.get("estimated_effort", "medium")
    }