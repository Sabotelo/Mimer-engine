import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from typing import Optional
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import uvicorn

from src.connectors.sms_engine import send_speed_to_lead_sms
from src.core.session_state import CallerState

app = FastAPI(
    title="Mimer Engine",
    description="Unified Harness Ecosystem for Voice AI, Speed-to-Lead, and Sales Flywheels",
    version="0.1.0"
)

class LeadPayload(BaseModel):
    name: str
    phone_number: str
    email: Optional[str] = None
    source: str = "web_ad"
    industry: str = "verkstad"

async def process_speed_to_lead(lead: LeadPayload):
    """Background pipeline triggered instantly when an ad lead comes in."""
    # 1. Initialize session state for this lead
    state = CallerState(
        customer_name=lead.name,
        caller_number=lead.phone_number,
        service_type=lead.industry
    )
    
    # 2. Dispatch instant Speed-to-Lead SMS
    await send_speed_to_lead_sms(lead.phone_number, lead.name, lead.industry)
    
    # 3. TODO: Trigger LiveKit Outbound Telephony Call via 46elks SIP trunk

@app.get("/health")
async def health_check():
    return {"status": "ok", "engine": "Mimer-engine", "harness": "active"}

@app.post("/api/v1/leads/webhook")
async def receive_ad_lead(lead: LeadPayload, background_tasks: BackgroundTasks):
    """Ingests ad leads and queues background Speed-to-Lead execution (<30s)."""
    background_tasks.add_task(process_speed_to_lead, lead)
    return {
        "status": "queued",
        "lead": lead.name,
        "message": f"Speed-to-lead workflow triggered for {lead.name} ({lead.industry})"
    }

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)