import json
import logging
import subprocess
import tempfile
import os
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


def scan_with_semgrep(code_content: str, file_path: str) -> Dict[str, Any]:
    results = {
        "tool": "semgrep",
        "findings": [],
        "errors": []
    }
    tmp_path = None
    
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix=file_path, delete=False) as tmp:
            tmp.write(code_content)
            tmp_path = tmp.name
        
        cmd = ["semgrep", "--json", "--quiet", tmp_path]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if proc.returncode in [0, 1]:
            try:
                parsed = json.loads(proc.stdout)
                results["findings"] = parsed.get("results", [])
            except json.JSONDecodeError:
                results["errors"].append("Failed to parse semgrep output")
        else:
            results["errors"].append(proc.stderr)
            
    except FileNotFoundError:
        results["errors"].append("Semgrep not installed")
    except subprocess.TimeoutExpired:
        results["errors"].append("Semgrep timeout")
    except Exception as e:
        results["errors"].append(str(e))
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
    
    return results


def scan_with_bandit(code_content: str, file_path: str) -> Dict[str, Any]:
    results = {
        "tool": "bandit",
        "findings": [],
        "errors": []
    }
    tmp_path = None
    
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix=file_path, delete=False) as tmp:
            tmp.write(code_content)
            tmp_path = tmp.name
        
        cmd = ["bandit", "-f", "json", tmp_path]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if proc.returncode in [0, 1]:
            try:
                parsed = json.loads(proc.stdout)
                results["findings"] = parsed.get("results", [])
            except json.JSONDecodeError:
                results["errors"].append("Failed to parse bandit output")
        else:
            results["errors"].append(proc.stderr)
            
    except FileNotFoundError:
        results["errors"].append("Bandit not installed")
    except subprocess.TimeoutExpired:
        results["errors"].append("Bandit timeout")
    except Exception as e:
        results["errors"].append(str(e))
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
    
    return results


async def analyze_file(file_path: str, code_content: str) -> Dict[str, Any]:
    logger.info(f"Analyzing file: {file_path}")
    
    ext = os.path.splitext(file_path)[1].lower()
    
    semgrep_results = {"tool": "semgrep", "findings": [], "errors": []}
    bandit_results = {"tool": "bandit", "findings": [], "errors": []}
    
    if ext in ['.py', '.js', '.ts', '.java', '.go', '.c', '.cpp', '.rb', '.php']:
        semgrep_results = scan_with_semgrep(code_content, file_path)
    
    if ext == '.py':
        bandit_results = scan_with_bandit(code_content, file_path)
    
    combined = {
        "file": file_path,
        "semgrep": semgrep_results,
        "bandit": bandit_results,
        "total_issues": len(semgrep_results.get("findings", [])) + len(bandit_results.get("findings", []))
    }
    
    return combined


async def analyze_commit_files(files: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    results = []
    
    for f in files:
        file_path = f.get("path", "")
        content = f.get("content", "")
        
        if content:
            result = await analyze_file(file_path, content)
            results.append(result)
    
    return results