import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from typing import Optional
from fastapi import FastAPI, BackgroundTasks, Form
from pydantic import BaseModel
import uvicorn

from src.connectors.sms_engine import send_speed_to_lead_sms
from src.core.session_state import CallerState

app = FastAPI(
    title="Mimer Engine",
    description="Speed-to-Lead Engine for Swedish Service Businesses",
    version="0.1.0"
)

class LeadPayload(BaseModel):
    name: str
    phone_number: str
    email: Optional[str] = None
    source: str = "meta_ads"
    industry: str = "bilverkstad"
    booking_url: str = "https://kundensverkstad.se/boka"

async def process_speed_to_lead(lead: LeadPayload):
    """Background pipeline triggered instantly when an ad lead comes in."""
    state = CallerState(
        customer_name=lead.name,
        caller_number=lead.phone_number,
        service_type=lead.industry
    )
    
    await send_speed_to_lead_sms(
        phone_number=lead.phone_number, 
        name=lead.name, 
        industry=lead.industry,
        booking_url=lead.booking_url
    )

@app.get("/health")
async def health_check():
    return {"status": "ok", "engine": "Mimer-engine"}

@app.post("/api/v1/leads/webhook")
async def receive_ad_lead(lead: LeadPayload, background_tasks: BackgroundTasks):
    """Ingests ad leads (Meta/Google Ads) and triggers instant outbound outreach."""
    background_tasks.add_task(process_speed_to_lead, lead)
    return {
        "status": "queued",
        "lead": lead.name,
        "message": f"Speed-to-lead workflow triggered for {lead.name} ({lead.industry})"
    }

@app.post("/api/v1/sms/incoming")
async def receive_incoming_sms(
    from_number: str = Form(alias="from"),
    to_number: str = Form(alias="to"),
    message: str = Form(...),
    sms_id: str = Form(alias="id")
):
    """
    Webhook target for 46elks incoming SMS notifications.
    Fires whenever a lead replies to a text message.
    """
    print(f"\n[INBOUND SMS RECEIVED] From: {from_number} | Message: '{message}' | ID: {sms_id}")
    
    # TODO: Route reply to session state / notify workshop staff via email or push
    
    return {"status": "received", "from": from_number}

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)