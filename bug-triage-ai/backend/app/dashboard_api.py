from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.database import get_db
from app import models

router = APIRouter()


class IssueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    repository: str
    commit_id: str
    file_name: Optional[str]
    issue_description: Optional[str]
    severity: str
    fix_plan: Optional[str]
    developer_email: Optional[str]
    status: str


class StatsResponse(BaseModel):
    total: int
    critical: int
    medium: int
    low: int


class CommitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    repo_name: str
    commit_hash: str
    author: Optional[str] = None
    message: Optional[str] = None
    created_at: Optional[str] = None


class CommitAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    commit_id: int
    file_name: str
    total_issues: int
    severity: str
    fix_plan: Optional[str]
    status: str


class CommitDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    repo_name: str
    commit_hash: str
    author: Optional[str] = None
    message: Optional[str] = None
    created_at: Optional[str] = None
    files: List[CommitAnalysisResponse]
    files_analyzed: int
    has_issues: bool


class RepoStatsResponse(BaseModel):
    repo: str
    total_commits: int
    total_issues: int
    severity: dict


class RepoIssueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    commit_id: str
    file_name: Optional[str] = None
    issue_description: Optional[str] = None
    severity: str
    status: str
    created_at: str


@router.get("/issues", response_model=List[IssueResponse])
def get_all_issues(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return db.query(models.Bug).order_by(models.Bug.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/issues/critical", response_model=List[IssueResponse])
def get_critical_issues(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return db.query(models.Bug).filter(
        models.Bug.severity == "critical"
    ).order_by(models.Bug.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/issues/medium", response_model=List[IssueResponse])
def get_medium_issues(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return db.query(models.Bug).filter(
        models.Bug.severity == "medium"
    ).order_by(models.Bug.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/issues/low", response_model=List[IssueResponse])
def get_low_issues(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return db.query(models.Bug).filter(
        models.Bug.severity == "low"
    ).order_by(models.Bug.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/commits", response_model=List[CommitResponse])
def get_commits(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    commits = db.query(models.Commit).order_by(models.Commit.created_at.desc()).offset(skip).limit(limit).all()
    result = []
    for c in commits:
        created = None
        if c.created_at is not None:
            created = c.created_at.isoformat()
        result.append(CommitResponse(
            id=c.id,
            repo_name=c.repo_name,
            commit_hash=c.commit_hash,
            author=c.author,
            message=c.message,
            created_at=created
        ))
    return result


@router.get("/commits/{commit_id}", response_model=CommitDetailResponse)
def get_commit_detail(commit_id: int, db: Session = Depends(get_db)):
    commit = db.query(models.Commit).filter(models.Commit.id == commit_id).first()
    if not commit:
        raise HTTPException(status_code=404, detail="Commit not found")
    
    analyses = db.query(models.CommitAnalysis).filter(
        models.CommitAnalysis.commit_id == commit_id
    ).all()
    
    files_analyzed = len(analyses)
    has_issues = any(a.total_issues > 0 for a in analyses)
    
    return CommitDetailResponse(
        id=commit.id,
        repo_name=commit.repo_name,
        commit_hash=commit.commit_hash,
        author=commit.author,
        message=commit.message,
        created_at=commit.created_at.isoformat() if commit.created_at is not None else None,
        files=[
            CommitAnalysisResponse(
                id=a.id,
                commit_id=a.commit_id,
                file_name=a.file_name,
                total_issues=a.total_issues,
                severity=a.severity,
                fix_plan=a.fix_plan,
                status=a.status
            ) for a in analyses
        ],
        files_analyzed=files_analyzed,
        has_issues=has_issues
    )


@router.get("/commits-by-hash/{commit_hash}")
def get_commit_by_hash(commit_hash: str, db: Session = Depends(get_db)):
    commit = db.query(models.Commit).filter(models.Commit.commit_hash == commit_hash).first()
    if not commit:
        raise HTTPException(status_code=404, detail="Commit not found")
    
    analyses = db.query(models.CommitAnalysis).filter(
        models.CommitAnalysis.commit_id == commit.id
    ).all()
    
    files_analyzed = len(analyses)
    has_issues = any(a.total_issues > 0 for a in analyses)
    
    return CommitDetailResponse(
        id=commit.id,
        repo_name=commit.repo_name,
        commit_hash=commit.commit_hash,
        author=commit.author,
        message=commit.message,
        created_at=commit.created_at.isoformat() if commit.created_at else None,
        files=[
            CommitAnalysisResponse(
                id=a.id,
                commit_id=a.commit_id,
                file_name=a.file_name,
                total_issues=a.total_issues,
                severity=a.severity,
                fix_plan=a.fix_plan,
                status=a.status
            ) for a in analyses
        ],
        files_analyzed=files_analyzed,
        has_issues=has_issues
    )


@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(models.Bug.id)).scalar() or 0
    critical = db.query(func.count(models.Bug.id)).filter(models.Bug.severity == "critical").scalar() or 0
    medium = db.query(func.count(models.Bug.id)).filter(models.Bug.severity == "medium").scalar() or 0
    low = db.query(func.count(models.Bug.id)).filter(models.Bug.severity == "low").scalar() or 0
    
    return StatsResponse(
        total=total,
        critical=critical,
        medium=medium,
        low=low
    )


@router.get("/issues/{issue_id}", response_model=IssueResponse)
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    bug = db.query(models.Bug).filter(models.Bug.id == issue_id).first()
    if not bug:
        raise HTTPException(status_code=404, detail="Issue not found")
    return bug


@router.put("/issues/{issue_id}/status")
def update_issue_status(issue_id: int, status: str, db: Session = Depends(get_db)):
    bug = db.query(models.Bug).filter(models.Bug.id == issue_id).first()
    if not bug:
        return {"error": "Issue not found"}
    
    bug.status = status
    db.commit()
    return {"success": True, "status": status}


@router.get("/repo/{owner}/{repo}", response_model=RepoStatsResponse)
def get_repo(owner: str, repo: str, db: Session = Depends(get_db)):
    repo_full_name = f"{owner}/{repo}"
    
    total_commits = db.query(func.count(models.Commit.id)).filter(
        models.Commit.repo_name == repo_full_name
    ).scalar() or 0
    
    total_issues = db.query(func.count(models.Bug.id)).filter(
        models.Bug.repository == repo_full_name
    ).scalar() or 0
    
    critical = db.query(func.count(models.Bug.id)).filter(
        models.Bug.repository == repo_full_name,
        models.Bug.severity == "critical"
    ).scalar() or 0
    
    high = db.query(func.count(models.Bug.id)).filter(
        models.Bug.repository == repo_full_name,
        models.Bug.severity == "high"
    ).scalar() or 0
    
    medium = db.query(func.count(models.Bug.id)).filter(
        models.Bug.repository == repo_full_name,
        models.Bug.severity == "medium"
    ).scalar() or 0
    
    low = db.query(func.count(models.Bug.id)).filter(
        models.Bug.repository == repo_full_name,
        models.Bug.severity == "low"
    ).scalar() or 0
    
    return RepoStatsResponse(
        repo=repo_full_name,
        total_commits=total_commits,
        total_issues=total_issues,
        severity={
            "critical": critical,
            "high": high,
            "medium": medium,
            "low": low
        }
    )


@router.get("/repo/{owner}/{repo}/commits", response_model=List[CommitResponse])
def get_repo_commits(owner: str, repo: str, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    repo_full_name = f"{owner}/{repo}"
    return db.query(models.Commit).filter(
        models.Commit.repo_name == repo_full_name
    ).order_by(models.Commit.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/repo/{owner}/{repo}/issues", response_model=List[RepoIssueResponse])
def get_repo_issues(owner: str, repo: str, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    repo_full_name = f"{owner}/{repo}"
    bugs = db.query(models.Bug).filter(
        models.Bug.repository == repo_full_name
    ).order_by(models.Bug.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        RepoIssueResponse(
            id=bug.id,
            commit_id=bug.commit_id,
            file_name=bug.file_name,
            issue_description=bug.issue_description,
            severity=bug.severity,
            status=bug.status,
            created_at=bug.created_at.isoformat() if bug.created_at else ""
        ) for bug in bugs
    ]


@router.get("/repo/{owner}/{repo}/stats", response_model=RepoStatsResponse)
def get_repo_stats(owner: str, repo: str, db: Session = Depends(get_db)):
    return get_repo(owner, repo, db)