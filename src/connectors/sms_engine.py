import os
import logging
import httpx
from pathlib import Path
from dotenv import load_dotenv

# Force-load .env explicitly from the project root directory
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT_DIR / ".env", override=True)

logger = logging.getLogger("mimer.sms")

# Clean new project 46elks variables
ELKS_API_USER = os.getenv("ELKS_API_USER")
ELKS_API_PASSWORD = os.getenv("ELKS_API_PASSWORD")
ELKS_FROM_NUMBER = os.getenv("ELKS_FROM_NUMBER", "MimerTech")

async def send_speed_to_lead_sms(
    phone_number: str, 
    name: str, 
    industry: str, 
    booking_url: str = "https://mimertech.com/boka"
) -> bool:
    """Dispatches initial Speed-to-Lead SMS (<10s latency)."""
    industry_display = industry.lower()

    message = (
        f"Hej {name}! Tack för din förfrågan gällande {industry_display}. "
        f"Vi försöker nå dig per telefon strax, men du kan även svara på detta SMS "
        f"eller boka en tid direkt här: {booking_url}"
    )

    return await _dispatch_sms(phone_number, message)

async def reply_to_incoming_sms(
    phone_number: str, 
    customer_message: str, 
    name: str = "Kunden",
    booking_url: str = "https://mimertech.com/boka"
) -> bool:
    """
    Automated Two-Way Reply Engine.
    Parses intent from customer reply and dispatches appropriate follow-up text.
    """
    msg_lower = customer_message.lower()

    if any(word in msg_lower for word in ["tid", "boka", "när", "öppet", "fredag", "imorgon", "kl"]):
        reply_text = (
            f"Tack för ditt meddelande {name}! Du kan se alla lediga tider och "
            f"slutföra din bokning direkt här: {booking_url} "
            f"Eller så ringer vi upp dig så fort verkstaden öppnar."
        )
    elif any(word in msg_lower for word in ["pris", "kostar", "offert"]):
        reply_text = (
            f"Hej {name}! Priset beror på bilmodell och omfattning. "
            f"Vår servicerådgivare kikar på detta och återkommer till dig inom kort!"
        )
    else:
        reply_text = (
            f"Tack för ditt svar! Vi har vidarebefordrat detta till personalen "
            f"som återkopplar till dig så snart som möjligt."
        )

    print(f"\n[AUTO-REPLY GENERATED] -> {phone_number}:\n'{reply_text}'\n")
    return await _dispatch_sms(phone_number, reply_text)

async def _dispatch_sms(to_number: str, message: str) -> bool:
    if not ELKS_API_USER or not ELKS_API_PASSWORD or "uXXXX" in ELKS_API_USER:
        print(f"\n[46ELKS DRY-RUN LOG] -> {to_number}:")
        print(f"'{message}'\n")
        return True

    url = "https://api.46elks.com/a1/sms"
    payload = {
        "from": ELKS_FROM_NUMBER,
        "to": to_number,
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
                print(f"[46ELKS LIVE SMS DELIVERED] ID: {res_data.get('id')} -> {to_number}")
                return True
            else:
                print(f"[46ELKS API ERROR {response.status_code}] {response.text}")
                return False
        except Exception as e:
            print(f"[46ELKS EXCEPTION] {e}")
            return False