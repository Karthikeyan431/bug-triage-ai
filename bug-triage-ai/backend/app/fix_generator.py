import json
import logging
from typing import Dict, Any, List
from langchain_groq import ChatGroq
from app import config

logger = logging.getLogger(__name__)


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=config.get_groq_key(),  # type: ignore
    temperature=0.2
)


async def generate_fix_plan(issue: str, severity: str, scan_data: Dict[str, Any]) -> Dict[str, Any]:
    scan_summary = json.dumps(scan_data, indent=2)
    
    prompt = f"""You are an expert software security engineer. Generate a detailed fix plan for the following vulnerability.

Vulnerability Details:
{issue}

Severity Level: {severity}

Scan Results:
{scan_summary}

Generate a comprehensive fix plan in JSON format:
{{
    "root_cause": "Explain the underlying cause of this vulnerability",
    "impact": "Describe the potential impact if not fixed",
    "affected_files": ["list of files that need modification"],
    "fix_steps": [
        "Step 1: Description",
        "Step 2: Description"
    ],
    "code_examples": {{
        "before": "vulnerable code example",
        "after": "fixed code example"
    }},
    "estimated_effort": "small | medium | large",
    "references": ["relevant security docs or links"]
}}

Respond ONLY with valid JSON."""
    
    try:
        response = await llm.ainvoke(prompt)
        fix_plan = json.loads(str(response.content))
        
        return {
            "root_cause": fix_plan.get("root_cause", ""),
            "impact": fix_plan.get("impact", ""),
            "affected_files": fix_plan.get("affected_files", []),
            "fix_steps": fix_plan.get("fix_steps", []),
            "code_examples": fix_plan.get("code_examples", {}),
            "estimated_effort": fix_plan.get("estimated_effort", "medium"),
            "references": fix_plan.get("references", [])
        }
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse fix plan JSON: {e}")
        return {
            "root_cause": "Analysis required",
            "impact": "Unknown",
            "affected_files": [],
            "fix_steps": ["Manual review required"],
            "code_examples": {},
            "estimated_effort": "medium",
            "references": []
        }
    except Exception as e:
        logger.error(f"Error generating fix plan: {e}")
        return {
            "root_cause": "Error in analysis",
            "impact": "Unknown",
            "affected_files": [],
            "fix_steps": ["Retry analysis"],
            "code_examples": {},
            "estimated_effort": "medium",
            "references": []
        }


async def generate_fix_summary(fix_plan: Dict[str, Any]) -> str:
    summary = f"""
Root Cause: {fix_plan.get('root_cause', 'N/A')}
Impact: {fix_plan.get('impact', 'N/A')}
Estimated Effort: {fix_plan.get('estimated_effort', 'N/A')}

Fix Steps:
"""
    for i, step in enumerate(fix_plan.get('fix_steps', []), 1):
        summary += f"{i}. {step}\n"
    
    return summary