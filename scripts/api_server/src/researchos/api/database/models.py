from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Researcher")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project_members = relationship("ProjectMember", back_populates="user")
    projects_owned = relationship("Project", back_populates="owner")

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", back_populates="projects_owned")
    members = relationship("ProjectMember", back_populates="project")
    papers = relationship("Paper", back_populates="project")
    jobs = relationship("PipelineJob", back_populates="project")

class ProjectMember(Base):
    __tablename__ = "project_members"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id"), primary_key=True)
    role = Column(String, default="Viewer")
    
    user = relationship("User", back_populates="project_members")
    project = relationship("Project", back_populates="members")

class Paper(Base):
    __tablename__ = "papers"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    canonical_id = Column(String, index=True)
    metadata_json = Column(JSON, nullable=True)
    status = Column(String, default="Imported")
    
    project = relationship("Project", back_populates="papers")

class PipelineJob(Base):
    __tablename__ = "pipeline_jobs"
    id = Column(String, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, default="PENDING")
    progress = Column(Integer, default=0)
    current_engine = Column(String, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    error = Column(String, nullable=True)
    logs = Column(String, nullable=True)
    
    project = relationship("Project", back_populates="jobs")

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id = Column(Integer, primary_key=True, index=True)
    token_hash = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    last_used_at = Column(DateTime, nullable=True)
    revoked_at = Column(DateTime, nullable=True)
    user_agent = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)

    user = relationship("User", backref="refresh_tokens")
