# incident_service/app/deps.py
from fastapi import Header, HTTPException, Depends
from jose import jwt
from typing import Dict, Any
import os

# For the mock, we'll not verify signature; just decode payload if given as "Bearer <token>"
# In real use: verify with secret and algorithms.

def get_mock_user(authorization: str = Header(None)) -> Dict[str, Any]:
    # Accept header: "Bearer <base64json>" - but simpler: we'll accept "Bearer mock-analyst"
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization")
    token = authorization.split(" ")[1] if " " in authorization else authorization
    # map token strings to mock users
    mapping = {
        "mock-admin": {"sub": "user_admin", "email": "admin@example.com", "name": "Admin", "organization_id": "org_1", "role": "admin"},
        "mock-analyst": {"sub": "user_analyst", "email": "analyst@example.com", "name": "Analyst", "organization_id": "org_1", "role": "analyst"},
        "mock-viewer": {"sub": "user_viewer", "email": "viewer@example.com", "name": "Viewer", "organization_id": "org_1", "role": "viewer"}
    }
    if token in mapping:
        return mapping[token]
    raise HTTPException(status_code=403, detail="Invalid mock token")
