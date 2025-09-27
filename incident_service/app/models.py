# incident_service/app/models.py
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

def now_iso():
    return datetime.utcnow()

class TimelineItem(BaseModel):
    timestamp: datetime = Field(default_factory=now_iso)
    action: str
    user_id: Optional[str]
    user_name: Optional[str]
    details: Optional[dict] = {}

class Comment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str]
    user_name: Optional[str]
    content: str
    created_at: datetime = Field(default_factory=now_iso)
    is_internal: bool = False

class IncidentIn(BaseModel):
    title: str
    description: Optional[str] = ""
    severity: str = Field(..., regex="^(critical|high|medium|low)$")
    status: str = Field(default="open", regex="^(open|investigating|resolved|closed)$")
    priority: int = Field(default=3, ge=1, le=5)
    assigned_to: Optional[str] = None
    assignee_name: Optional[str] = None
    organization_id: Optional[str] = None
    workspace_id: Optional[str] = None
    tags: List[str] = []
    affected_systems: List[str] = []
    incident_type: str = Field(default="other", regex="^(security_breach|data_leak|malware|phishing|other)$")

class IncidentDB(IncidentIn):
    id: str
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    timeline: List[TimelineItem] = []
    comments: List[Comment] = []

    class Config:
        orm_mode = True
