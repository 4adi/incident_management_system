# incident_service/app/repository.py
import os
from motor.motor_asyncio import AsyncIOMotorClient
from typing import List, Optional
from datetime import datetime
import asyncio
import redis.asyncio as redis
from .models import IncidentDB, TimelineItem, Comment
from bson.objectid import ObjectId
import uuid

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017")
REDIS_URI = os.getenv("REDIS_URI", "redis://redis:6379/0")

class Repo:
    def __init__(self):
        self.mongo_client = AsyncIOMotorClient(MONGO_URI)
        self.db = self.mongo_client["incidents_db"]
        self.col = self.db["incidents"]
        self.redis = None

    async def init_redis(self):
        if not self.redis:
            self.redis = redis.from_url(
                REDIS_URI, encoding="utf-8", decode_responses=True
            )

    async def create_indexes(self):
        await self.col.create_index("organization_id")
        await self.col.create_index([("created_at", -1)])
        await self.col.create_index("id", unique=True)

    async def create_incident(self, data: dict) -> dict:
        await self.init_redis()
        incident = data.copy()
        incident["id"] = str(uuid.uuid4())
        incident["created_at"] = datetime.utcnow()
        incident["updated_at"] = incident["created_at"]
        incident["timeline"] = [{
            "timestamp": incident["created_at"],
            "action": "created",
            "user_id": None,
            "user_name": None,
            "details": {}
        }]
        incident["comments"] = []
        await self.col.insert_one(incident)
        # Flush related cache
        await self.redis.delete("incident:list")
        return incident

    async def list_incidents(self, skip=0, limit=20) -> List[dict]:
        await self.init_redis()
        cache_key = f"incident:list:{skip}:{limit}"
        cached = await self.redis.get(cache_key)
        if cached:
            import json
            return json.loads(cached)
        cursor = self.col.find().sort("created_at", -1).skip(skip).limit(limit)
        results = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        import json
        await self.redis.set(cache_key, json.dumps(results), ex=60)  # TTL 60s
        return results

    async def get_incident(self, incident_id: str) -> Optional[dict]:
        await self.init_redis()
        doc = await self.col.find_one({"id": incident_id})
        return doc

    async def update_incident(self, incident_id: str, patch: dict, user_info=None):
        await self.init_redis()
        now = datetime.utcnow()
        patch["updated_at"] = now
        old = await self.col.find_one({"id": incident_id})
        if not old:
            return None
        # write audit timeline
        timeline_item = {
            "timestamp": now,
            "action": "updated",
            "user_id": user_info.get("sub") if user_info else None,
            "user_name": user_info.get("name") if user_info else None,
            "details": patch
        }
        await self.col.update_one({"id": incident_id}, {"$set": patch, "$push": {"timeline": timeline_item}})
        # invalidate caches
        await self.redis.flushdb()
        new = await self.col.find_one({"id": incident_id})
        return new

    async def add_comment(self, incident_id: str, comment: dict, user_info=None):
        await self.init_redis()
        c = {
            "id": str(uuid.uuid4()),
            "user_id": user_info.get("sub") if user_info else None,
            "user_name": user_info.get("name") if user_info else None,
            "content": comment["content"],
            "created_at": datetime.utcnow(),
            "is_internal": comment.get("is_internal", False)
        }
        timeline_item = {
            "timestamp": c["created_at"],
            "action": "commented",
            "user_id": c["user_id"],
            "user_name": c["user_name"],
            "details": {"comment_id": c["id"]}
        }
        await self.col.update_one({"id": incident_id}, {"$push": {"comments": c, "timeline": timeline_item}, "$set": {"updated_at": datetime.utcnow()}})
        await self.redis.flushdb()
        return c

    async def assign_incident(self, incident_id: str, assign_to: dict, user_info=None):
        await self.init_redis()
        now = datetime.utcnow()
        patch = {
            "assigned_to": assign_to.get("user_id"),
            "assignee_name": assign_to.get("user_name"),
            "updated_at": now
        }
        timeline_item = {
            "timestamp": now,
            "action": "assigned",
            "user_id": user_info.get("sub") if user_info else None,
            "user_name": user_info.get("name") if user_info else None,
            "details": {"assigned_to": assign_to}
        }
        await self.col.update_one({"id": incident_id}, {"$set": patch, "$push": {"timeline": timeline_item}})
        await self.redis.flushdb()
        updated = await self.col.find_one({"id": incident_id})
        return updated
