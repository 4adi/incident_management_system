# notification_service/app/main.py
import uvicorn
from fastapi import FastAPI
from .notifications import router

app = FastAPI(title="Notification Service")
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8100)
