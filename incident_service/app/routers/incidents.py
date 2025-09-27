# incident_service/app/routers/incidents.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from ..schemas import IncidentCreate, IncidentOut, IncidentUpdate, CommentCreate
from ..repository import Repo
from ..deps import get_mock_user
import httpx
import os

router = APIRouter()
repo = Repo()

# helper to publish Dapr pub/sub event
async def publish_event(topic: str, payload: dict):
    dapr_pubsub_url = os.getenv("DAPR_PUBSUB_URL", "http://localhost:3500/v1.0/publish/pubsub")
    async with httpx.AsyncClient() as client:
        try:
            await client.post(f"{dapr_pubsub_url}/{topic}", json=payload, timeout=5.0)
        except Exception:
            # ignore in starter
            pass

@router.post("/api/v1/incidents", response_model=dict, status_code=201)
async def create_incident(payload: IncidentCreate, user=Depends(get_mock_user)):
    doc = payload.dict()
    doc.update({
        "status": "open",
        "assigned_to": None,
        "assignee_name": None,
        "organization_id": user["organization_id"]
    })
    created = await repo.create_incident(doc)
    # publish created event
    await publish_event("incident.created", {"incident_id": created["id"], "severity": created["severity"]})
    return created

@router.get("/api/v1/incidents", response_model=List[dict])
async def list_incidents(skip: int = 0, limit: int = 20, user=Depends(get_mock_user)):
    return await repo.list_incidents(skip=skip, limit=limit)

@router.get("/api/v1/incidents/{id}", response_model=dict)
async def get_incident(id: str, user=Depends(get_mock_user)):
    doc = await repo.get_incident(id)
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    return doc

@router.patch("/api/v1/incidents/{id}", response_model=dict)
async def patch_incident(id: str, patch: IncidentUpdate, user=Depends(get_mock_user)):
    patch_dict = {k: v for k, v in patch.dict().items() if v is not None}
    updated = await repo.update_incident(id, patch_dict, user_info=user)
    if not updated:
        raise HTTPException(status_code=404, detail="Not found")
    # publish update event
    await publish_event("incident.updated", {"incident_id": id, "changes": patch_dict})
    return updated

@router.post("/api/v1/incidents/{id}/comments", response_model=dict)
async def add_comment(id: str, body: CommentCreate, user=Depends(get_mock_user)):
    comment = await repo.add_comment(id, body.dict(), user_info=user)
    await publish_event("incident.commented", {"incident_id": id, "comment_id": comment["id"]})
    return comment

@router.get("/api/v1/incidents/{id}/timeline", response_model=list)
async def get_timeline(id: str, user=Depends(get_mock_user)):
    doc = await repo.get_incident(id)
    if not doc: raise HTTPException(status_code=404, detail="Not found")
    return doc.get("timeline", [])

@router.post("/api/v1/incidents/{id}/assign", response_model=dict)
async def assign_incident(id: str, body: dict, user=Depends(get_mock_user)):
    # body: {"user_id": "...", "user_name": "..."}
    updated = await repo.assign_incident(id, body, user_info=user)
    if not updated:
        raise HTTPException(status_code=404, detail="Not found")
    await publish_event("incident.assigned", {"incident_id": id, "assigned_to": body})
    return updated
