# scripts/seed_data.py
import asyncio
import httpx
import random
import os

INCIDENT_SERVICE = os.getenv("INCIDENT_SERVICE_URL", "http://localhost:8000")

severities = ["critical","high","medium","low"]
types = ["security_breach","data_leak","malware","phishing","other"]

async def seed(n=50):
    async with httpx.AsyncClient() as client:
        for i in range(n):
            payload = {
                "title": f"Seed incident #{i+1}",
                "description": "This is seeded incident for demo",
                "severity": random.choice(severities),
                "priority": random.randint(1,5),
                "incident_type": random.choice(types)
            }
            r = await client.post(f"{INCIDENT_SERVICE}/api/v1/incidents", json=payload, headers={"Authorization": "Bearer mock-admin"})
            print("Created:", r.status_code, (await r.aread())[:100])

if __name__ == "__main__":
    asyncio.run(seed(50))
