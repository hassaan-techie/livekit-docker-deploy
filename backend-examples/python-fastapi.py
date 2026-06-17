"""
LiveKit Token Server - Python/FastAPI Example

Install: pip install fastapi uvicorn livekit-api python-dotenv
Run: uvicorn server:app --reload --port 8000
"""

import os
import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from livekit import api
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("livekit-backend")

app = FastAPI(title="LiveKit Token Server")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# CONFIGURATION
# ============================================

API_KEY = os.getenv("LIVEKIT_API_KEY", "app")
API_SECRET = os.getenv("LIVEKIT_API_SECRET", "")
LIVEKIT_URL = os.getenv("LIVEKIT_URL", "wss://livekit.yourdomain.com")


# ============================================
# REQUEST/RESPONSE MODELS
# ============================================

class TokenRequest(BaseModel):
    user_id: str
    user_name: Optional[str] = None
    room_id: str
    role: str = "participant"
    ttl: Optional[int] = 86400  # 24 hours

class TokenResponse(BaseModel):
    token: str
    room_name: str
    livekit_url: str
    expires_in: str
    generated_at: str


# ============================================
# ROUTES
# ============================================

@app.get("/")
def root():
    return {
        "service": "LiveKit Token Server",
        "version": "1.0.0",
        "livekit_url": LIVEKIT_URL,
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.post("/token", response_model=TokenResponse)
def create_token(request: TokenRequest):
    """
    Generate a LiveKit access token.
    
    - **request**: Token generation parameters
    """
    if not API_SECRET:
        raise HTTPException(status_code=500, detail="API secret not configured")
    
    # Create token
    token = api.AccessToken(
        API_KEY,
        API_SECRET,
    ).with_identity(
        f"{request.role}-{request.user_id}"
    ).with_name(
        request.user_name or request.user_id
    ).with_ttl(
        timedelta(seconds=request.ttl)
    )
    
    # Set grants
    grants = api.VideoGrants(
        room_join=True,
        room=request.room_id,
        can_publish=True,
        can_subscribe=True,
        can_publish_data=True,
        hidden=False,
        recorder=False,
    )
    
    # Admin roles get additional permissions
    admin_roles = ["admin", "host"]
    if request.role in admin_roles:
        grants.room_admin = True
        grants.can_publish = True
        grants.recorder = True
    
    token.with_grants(grants)
    
    # Add metadata
    token.metadata = {
        "role": request.role,
        "user_id": request.user_id,
        "generated_at": datetime.utcnow().isoformat(),
    }
    
    jwt = token.to_jwt()
    
    logger.info(f"Token created: room={request.room_id}, user={request.user_id}, role={request.role}")
    
    return TokenResponse(
        token=jwt,
        room_name=request.room_id,
        livekit_url=LIVEKIT_URL,
        expires_in=f"{request.ttl}s",
        generated_at=datetime.utcnow().isoformat(),
    )


@app.get("/rooms")
def list_rooms():
    """List active rooms (requires admin)."""
    # NOTE: Connect to LiveKit RoomService for real room listing
    return {
        "rooms": [],
        "note": "Connect to LiveKit RoomService for real data",
    }


@app.post("/webhooks/livekit")
def handle_webhook(payload: dict):
    """Handle LiveKit webhook events."""
    event_type = payload.get("event")
    room = payload.get("room", {})
    room_name = room.get("name", "")
    participant = payload.get("participant", {})
    identity = participant.get("identity", "unknown")
    
    logger.info(f"Webhook: {event_type} | Room: {room_name} | Identity: {identity}")
    
    if event_type == "participant_joined":
        logger.info(f"Participant joined: {identity} in {room_name}")
    elif event_type == "participant_left":
        logger.info(f"Participant left: {identity} from {room_name}")
    elif event_type == "room_finished":
        logger.info(f"Room ended: {room_name}")
    
    return {"status": "processed", "event": event_type}


# ============================================
# START
# ============================================

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
