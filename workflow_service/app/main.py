# workflow_service/app/main.py
import asyncio
from fastapi import FastAPI
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import httpx
import os
from datetime import datetime, timedelta

app = FastAPI(title="Workflow Service")
scheduler = AsyncIOScheduler()
INCIDENT_SERVICE_URL = os.getenv("INCIDENT_SERVICE_URL", "http://incident_service:8000")

async def auto_assign():
    # Naive auto-assignment: find most recent unassigned incident and assign to "user_analyst"
    print("Running auto-assign job")
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{INCIDENT_SERVICE_URL}/api/v1/incidents?limit=10")
        if resp.status_code != 200:
            return
        incidents = resp.json()
        for inc in incidents:
            if not inc.get("assigned_to"):
                # assign
                payload = {"user_id": "user_analyst", "user_name": "Auto-Analyst"}
                await client.post(f"{INCIDENT_SERVICE_URL}/api/v1/incidents/{inc['id']}/assign", json=payload, headers={"Authorization": "Bearer mock-admin"})

async def daily_summary():
    print("Running daily summary job at", datetime.utcnow())
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{INCIDENT_SERVICE_URL}/api/v1/incidents?limit=100")
        if resp.status_code != 200:
            return
        incidents = resp.json()
        # build a simple summary
        summary = {"total": len(incidents)}
        # publish the summary to Dapr or log; here we just print
        print("Daily summary:", summary)

@app.on_event("startup")
async def start_scheduler():
    scheduler.add_job(lambda: asyncio.create_task(auto_assign()), "interval", minutes=5, id="auto_assign")
    scheduler.add_job(lambda: asyncio.create_task(daily_summary()), "cron", hour=0, minute=5, id="daily_summary")  # UTC
    scheduler.start()

@app.get("/health")
async def health():
    return {"status": "ok"}
