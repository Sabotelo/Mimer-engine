import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from typing import Optional, Dict, Any
from fastapi import FastAPI, BackgroundTasks, Form, Request
from pydantic import BaseModel, Field
import uvicorn

from src.connectors.sms_engine import send_speed_to_lead_sms, reply_to_incoming_sms
from src.connectors.voice_engine import trigger_outbound_voice_call
from src.core.session_state import CallerState

app = FastAPI(
    title="Mimer Engine",
    description="Speed-to-Lead & AI Nurture Engine for Swedish Service Businesses",
    version="0.2.0"
)

# Local State Store (Tracks lead lifecycle and scoring)
active_leads: Dict[str, Dict[str, Any]] = {}

class LeadPayload(BaseModel):
    name: str = Field(..., example="Damian")
    phone_number: str = Field(..., example="+46701234567")
    email: Optional[str] = Field(None, example="test@mimertech.com")
    source: str = Field("lovable_form", example="lovable_form")
    industry: str = Field("bilverkstad", example="bilverkstad")
    booking_url: str = Field("https://mimertech.com/boka", example="https://kundensverkstad.se/boka")
    custom_notes: Optional[str] = Field(None, example="Vill byta bromsar fram")

async def process_speed_to_lead(lead: LeadPayload):
    """Module 2: Instant Speed-to-Lead execution pipeline."""
    state = CallerState(
        customer_name=lead.name,
        caller_number=lead.phone_number,
        service_type=lead.industry
    )
    
    # Track lead state & score
    active_leads[lead.phone_number] = {
        "name": lead.name,
        "industry": lead.industry,
        "status": "new_lead",
        "score": "HOT",
        "booking_url": lead.booking_url,
        "last_message": None,
        "notes": lead.custom_notes
    }

    # 1. Instant SMS (<10s)
    await send_speed_to_lead_sms(
        phone_number=lead.phone_number, 
        name=lead.name, 
        industry=lead.industry,
        booking_url=lead.booking_url
    )

    # 2. Outbound Voice AI Dispatch (<30s)
    await trigger_outbound_voice_call(
        phone_number=lead.phone_number,
        name=lead.name,
        industry=lead.industry,
        custom_notes=lead.custom_notes
    )

@app.get("/health")
async def health_check():
    return {"status": "ok", "engine": "Mimer-engine", "active_leads_count": len(active_leads)}

# --- WEBHOOK INGESTION (Module 1) ---

@app.post("/api/v1/leads/webhook")
async def receive_ad_lead(lead: LeadPayload, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_speed_to_lead, lead)
    return {"status": "queued", "lead": lead.name}

@app.post("/api/v1/leads/lovable")
async def receive_lovable_form(request: Request, background_tasks: BackgroundTasks):
    data = await request.json()
    lead = LeadPayload(
        name=data.get("name") or data.get("full_name") or "Kund",
        phone_number=data.get("phone") or data.get("phone_number") or "",
        email=data.get("email"),
        source="lovable_landing_page",
        industry=data.get("industry", "bilverkstad"),
        booking_url=data.get("booking_url", "https://mimertech.com/boka"),
        custom_notes=data.get("message") or data.get("notes")
    )
    background_tasks.add_task(process_speed_to_lead, lead)
    return {"status": "queued", "lead": lead.name}

# --- 2-WAY CONVERSATIONAL SMS & NURTURE (Module 3) ---

@app.post("/api/v1/sms/incoming")
async def receive_incoming_sms(
    background_tasks: BackgroundTasks,
    from_number: str = Form(alias="from"),
    to_number: str = Form(alias="to"),
    message: str = Form(...),
    sms_id: str = Form(alias="id")
):
    """Fires when customer replies to an SMS."""
    print(f"\n[INBOUND SMS RECEIVED] From: {from_number} | Msg: '{message}'")
    
    lead_info = active_leads.get(from_number, {"name": "Kund", "booking_url": "https://mimertech.com/boka"})
    
    # Update lead status
    active_leads[from_number] = {
        **lead_info,
        "status": "engaged_replied",
        "last_message": message
    }

    # Auto-dispatch two-way SMS reply back to customer
    background_tasks.add_task(
        reply_to_incoming_sms,
        phone_number=from_number,
        customer_message=message,
        name=lead_info.get("name", "Kund"),
        booking_url=lead_info.get("booking_url", "https://mimertech.com/boka")
    )
    
    return {"status": "received", "from": from_number}

# --- MANAGER SUMMARY REPORT (From Video) ---

@app.get("/api/v1/manager/summary")
async def get_manager_summary():
    """Daily summary report for workshop managers showing lead activity & pipeline state."""
    total_leads = len(active_leads)
    hot_leads = [v for v in active_leads.values() if v.get("status") == "engaged_replied"]
    
    return {
        "summary": {
            "total_leads_captured": total_leads,
            "hot_leads_engaged": len(hot_leads),
            "conversion_rate": f"{(len(hot_leads)/total_leads*100) if total_leads > 0 else 0:.1f}%"
        },
        "lead_pipeline": active_leads
    }

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)