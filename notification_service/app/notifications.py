# notification_service/app/notifications.py
from fastapi import APIRouter, Request
from typing import List
import logging
from motor.motor_asyncio import AsyncIOMotorClient
import os

router = APIRouter()
MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017")

client = AsyncIOMotorClient(MONGO_URI)
db = client["notifications_db"]
col = db["history"]

logger = logging.getLogger("notification_service")
logger.setLevel(logging.INFO)

async def create_notification_record(payload: dict):
    await col.insert_one(payload)

# Dapr will POST to the subscription endpoint with events
@router.post("/dapr/subscribe")
async def get_subscriptions():
    # Dapr subscription discovery endpoint — respond with topics to subscribe
    # But typically this is used when running Dapr sidecar. For demo, keep simple.
    return [
        {"pubsubname": "pubsub", "topic": "incident.created"},
        {"pubsubname": "pubsub", "topic": "incident.updated"},
        {"pubsubname": "pubsub", "topic": "incident.assigned"},
        {"pubsubname": "pubsub", "topic": "incident.commented"},
    ]

@router.post("/incident.created")
async def on_incident_created(request: Request):
    event = await request.json()
    logger.info("Notification: incident.created -> %s", event)
    await create_notification_record({"type": "incident.created", "payload": event})
    return {"status": "ok"}

@router.post("/incident.updated")
async def on_incident_updated(request: Request):
    event = await request.json()
    logger.info("Notification: incident.updated -> %s", event)
    await create_notification_record({"type": "incident.updated", "payload": event})
    return {"status": "ok"}

@router.post("/incident.assigned")
async def on_incident_assigned(request: Request):
    event = await request.json()
    logger.info("Notification: incident.assigned -> %s", event)
    await create_notification_record({"type": "incident.assigned", "payload": event})
    return {"status": "ok"}

@router.post("/api/v1/notifications/history")
async def history(limit: int = 50):
    cursor = col.find().sort("_id", -1).limit(limit)
    out = []
    async for r in cursor:
        r["_id"] = str(r["_id"])
        out.append(r)
    return out

@router.get("/api/v1/notifications/incident/{incident_id}")
async def history_for_incident(incident_id: str):
    cursor = col.find({"payload.incident_id": incident_id})
    out = []
    async for r in cursor:
        r["_id"] = str(r["_id"])
        out.append(r)
    return out
