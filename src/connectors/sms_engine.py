import os
import logging
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("mimer.sms")

ELKS_API_USER = os.getenv("ELKS_API_USER")
ELKS_API_PASSWORD = os.getenv("ELKS_API_PASSWORD")
ELKS_FROM_NUMBER = os.getenv("ELKS_FROM_NUMBER", "MimerTech")

async def send_speed_to_lead_sms(phone_number: str, name: str, industry: str) -> bool:
    """
    Dispatches a real-time Speed-to-Lead SMS via 46elks (<10s latency).
    Falls back to console log if API credentials are not yet present.
    """
    message = (
        f"Hej {name}! Tack för din förfrågan gällande {industry}. "
        f"Vi försöker nå dig per telefon strax, men du kan även svara på detta SMS "
        f"eller boka en tid direkt här: https://mimer.ai/boka"
    )

    # Fallback dry-run mode if credentials are missing
    if not ELKS_API_USER or not ELKS_API_PASSWORD or "uXXXX" in ELKS_API_USER:
        print(f"\n[46ELKS DRY-RUN LOG] -> {phone_number}:")
        print(f"'{message}'")
        print("(Set live ELKS_API_USER and ELKS_API_PASSWORD in .env to deliver real SMS)\n")
        return True

    url = "https://api.46elks.com/a1/sms"
    payload = {
        "from": ELKS_FROM_NUMBER,
        "to": phone_number,
        "message": message
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                url,
                data=payload,
                auth=(ELKS_API_USER, ELKS_API_PASSWORD),
                timeout=10.0
            )
            
            if response.status_code in (200, 201):
                res_data = response.json()
                print(f"\n[46ELKS LIVE SMS DELIVERED] ID: {res_data.get('id')} -> {phone_number}")
                return True
            else:
                print(f"\n[46ELKS API ERROR {response.status_code}] {response.text}")
                return False
                
        except Exception as e:
            print(f"\n[46ELKS CONNECTION EXCEPTION] {e}")
            return False