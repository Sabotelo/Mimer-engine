import logging
import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

load_dotenv(override=True)

logger = logging.getLogger("mimer.main")

app = FastAPI(title="Mimer Engine API")

try:
    from src.connectors.sms_engine import send_speed_to_lead_sms
    from src.connectors.voice_engine import trigger_outbound_voice_call
    from src.config.numbers import get_business_by_phone
except ImportError:
    from connectors.sms_engine import send_speed_to_lead_sms
    from connectors.voice_engine import trigger_outbound_voice_call
    from config.numbers import get_business_by_phone

@app.post("/api/v1/leads/webhook")
async def handle_lead_webhook(lead: dict):
    logger.info(f"Mottog lead från {lead.get('name')} ({lead.get('phone_number')}) - Bransch: {lead.get('industry')}")
    
    sms_success = await send_speed_to_lead_sms(
        phone_number=lead.get("phone_number"),
        name=lead.get("name"),
        industry=lead.get("industry"),
        booking_url=lead.get("booking_url")
    )

    voice_success = await trigger_outbound_voice_call(
        phone_number=lead.get("phone_number"),
        name=lead.get("name"),
        industry=lead.get("industry"),
        custom_notes=lead.get("custom_notes")
    )

    return {
        "status": "success",
        "sms_dispatched": sms_success,
        "voice_dispatched": voice_success,
        "lead": lead
    }

@app.post("/api/v1/voice/inbound")
async def handle_inbound_voice(request: Request):
    form_data = await request.form()
    
    caller = form_data.get("from")
    called = form_data.get("to") # +46766865874

    business_info = get_business_by_phone(called) or {}
    industry = business_info.get("industry", "default")
    logger.info(f"[46ELKS INBOUND CALL] Från: {caller} till {called} -> Bransch: {industry}")

    # Bygg SIP URI med rätt LiveKit SIP-domän och det anringda numret
    sip_uri = f"sip:{called}@5xsc9330pw5.sip.livekit.cloud"

    logger.info(f"[46ELKS ROUTING] Kopplar samtal till SIP URI: {sip_uri}")

    return JSONResponse(content={
        "connect": sip_uri
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)