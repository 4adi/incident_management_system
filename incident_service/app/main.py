# incident_service/app/main.py
import uvicorn
from fastapi import FastAPI
from .routers import incidents
from .repository import Repo
import asyncio

app = FastAPI(title="Incident Service")

app.include_router(incidents.router)

@app.on_event("startup")
async def startup():
    repo = incidents.repo
    await repo.create_indexes()
    await repo.init_redis()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
