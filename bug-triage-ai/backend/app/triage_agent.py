from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict, Any
import logging
import json
from app import config

logger = logging.getLogger(__name__)


class TriageState(TypedDict):
    issue_description: str
    affected_code: str
    severity: str
    root_cause: str
    affected_files: List[str]
    fix_steps: List[str]
    estimated_effort: str
    raw_analysis: str


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=config.get_groq_key(),  # type: ignore
    temperature=0.3
)


async def extract_issue(state: TriageState) -> TriageState:
    findings = state.get("affected_code", "")
    if not findings:
        state["issue_description"] = "No issues detected"
        return state
    
    prompt = f"""Analyze the following code scan findings and extract the key security vulnerabilities or bugs.
For each issue, identify:
1. The vulnerability type
2. The affected code/line
3. A brief description of the issue

Findings:
{findings}

Provide a structured summary of all issues found."""
    
    response = await llm.ainvoke(prompt)
    state["issue_description"] = str(response.content)
    state["raw_analysis"] = str(response.content)
    return state


async def classify_bug(state: TriageState) -> TriageState:
    issue = state.get("issue_description", "")
    
    prompt = f"""Classify the following bug/vulnerability into ONE of these categories:
- critical: Security vulnerabilities, SQL injection, remote code execution, authentication bypass
- medium: Runtime bugs, memory leaks, performance issues, logic errors
- low: Code smells, minor issues, best practice violations

Issue:
{issue}

Respond with only ONE word: critical, medium, or low."""
    
    response = await llm.ainvoke(prompt)
    severity = str(response.content).strip().lower()
    
    if severity not in ["critical", "medium", "low"]:
        severity = "medium"
    
    state["severity"] = severity
    return state


async def route_severity(state: TriageState) -> TriageState:
    severity = state.get("severity", "medium")
    
    logger.info(f"Routed to severity: {severity}")
    return state


async def generate_fix_plan(state: TriageState) -> TriageState:
    issue = state.get("issue_description", "")
    severity = state.get("severity", "medium")
    findings = state.get("affected_code", "")
    
    prompt = f"""You are a senior software engineer. Generate a structured fix plan for the following issue.

Issue Details:
{issue}

Severity: {severity}

Scan Findings:
{findings}

Generate a JSON response with these fields:
{{
    "root_cause": "Primary cause of the vulnerability",
    "affected_files": ["list of affected file paths"],
    "fix_steps": ["step 1", "step 2", "step 3"],
    "estimated_effort": "small/medium/large"
}}

Respond ONLY with valid JSON, no additional text."""
    
    response = await llm.ainvoke(prompt)
    
    try:
        fix_data = json.loads(str(response.content))
        state["root_cause"] = fix_data.get("root_cause", "")
        state["affected_files"] = fix_data.get("affected_files", [])
        state["fix_steps"] = fix_data.get("fix_steps", [])
        state["estimated_effort"] = fix_data.get("estimated_effort", "medium")
    except:
        state["fix_steps"] = [str(response.content)[:200]]
        state["root_cause"] = "Analysis required"
        state["estimated_effort"] = "medium"
    
    return state


async def run_triage_pipeline(
    issue_description: str,
    affected_code: str,
    affected_files: List[str]
) -> Dict[str, Any]:
    workflow = StateGraph(TriageState)
    
    workflow.add_node("extract", extract_issue)
    workflow.add_node("classify", classify_bug)
    workflow.add_node("route", route_severity)
    workflow.add_node("fix", generate_fix_plan)
    
    workflow.set_entry_point("extract")
    workflow.add_edge("extract", "classify")
    workflow.add_edge("classify", "route")
    workflow.add_edge("route", "fix")
    workflow.add_edge("fix", END)
    
    graph = workflow.compile()
    
    initial_state: TriageState = {
        "issue_description": issue_description,
        "affected_code": affected_code,
        "severity": "medium",
        "root_cause": "",
        "affected_files": affected_files,
        "fix_steps": [],
        "estimated_effort": "medium",
        "raw_analysis": ""
    }
    
    result = await graph.ainvoke(initial_state)
    
    return {
        "issue_description": result.get("issue_description", ""),
        "severity": result.get("severity", "medium"),
        "root_cause": result.get("root_cause", ""),
        "affected_files": result.get("affected_files", []),
        "fix_steps": result.get("fix_steps", []),
        "estimated_effort": result.get("estimated_effort", "medium")
    }