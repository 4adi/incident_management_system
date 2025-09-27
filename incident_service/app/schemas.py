# incident_service/app/schemas.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .models import TimelineItem, Comment

class IncidentCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    severity: str
    priority: int = 3
    incident_type: str

class IncidentUpdate(BaseModel):
    title: Optional[str]
    description: Optional[str]
    severity: Optional[str]
    status: Optional[str]
    priority: Optional[int]
    assigned_to: Optional[str]
    assignee_name: Optional[str]
    tags: Optional[List[str]]
    affected_systems: Optional[List[str]]

class CommentCreate(BaseModel):
    content: str
    is_internal: bool = False

class IncidentOut(BaseModel):
    id: str
    title: str
    description: Optional[str]
    severity: str
    status: str
    priority: int
    assigned_to: Optional[str]
    assignee_name: Optional[str]
    incident_type: str
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
    tags: List[str]
    affected_systems: List[str]
    timeline: List[TimelineItem]
    comments: List[Comment]
