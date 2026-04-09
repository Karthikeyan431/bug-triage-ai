from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Commit(Base):
    __tablename__ = "commits"

    id = Column(Integer, primary_key=True, index=True)
    repo_name = Column(String(255), nullable=False)
    commit_hash = Column(String(255), nullable=False)
    author = Column(String(255), nullable=True)
    message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    analyses = relationship("CommitAnalysis", back_populates="commit", cascade="all, delete-orphan")


class CommitAnalysis(Base):
    __tablename__ = "commit_analysis"

    id = Column(Integer, primary_key=True, index=True)
    commit_id = Column(Integer, ForeignKey("commits.id"), nullable=False)
    file_name = Column(String(500), nullable=False)
    total_issues = Column(Integer, default=0)
    severity = Column(String(50), default="none")
    fix_plan = Column(Text, nullable=True)
    status = Column(String(50), default="no_issues")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    commit = relationship("Commit", back_populates="analyses")


class Bug(Base):
    __tablename__ = "bugs"

    id = Column(Integer, primary_key=True, index=True)
    repository = Column(String(255), nullable=False)
    commit_id = Column(String(255), nullable=False)
    file_name = Column(String(500), nullable=True)
    issue_description = Column(Text, nullable=True)
    severity = Column(String(50), nullable=False)
    fix_plan = Column(Text, nullable=True)
    developer_email = Column(String(255), nullable=True)
    status = Column(String(50), default="open")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    scan_tool = Column(String(100), nullable=False)
    results = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())