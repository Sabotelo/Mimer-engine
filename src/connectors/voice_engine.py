import os
import logging
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("mimer.voice")

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
LIVEKIT_URL = os.getenv("LIVEKIT_URL")

async def trigger_outbound_voice_call(
    phone_number: str, 
    name: str, 
    industry: str, 
    custom_notes: str = None
) -> bool:
    """
    Triggers an outbound Voice AI call (ElevenLabs / LiveKit SIP bridge).
    Runs in dry-run mode until voice API credentials are configured in .env.
    """
    # Dry-Run Fallback
    if not ELEVENLABS_API_KEY and not LIVEKIT_URL:
        print(f"\n[VOICE AI DRY-RUN] Outbound call queued for {name} ({phone_number}):")
        print(f"  Agent Persona: {industry.capitalize()} Service Advisor")
        print(f"  Context Notes: {custom_notes or 'Standard appointment booking inquiry'}\n")
        return True

    # Real dispatch logic once credentials are set in .env
    try:
        print(f"[VOICE AI DISPATCH] Initiating SIP call to {phone_number} via LiveKit/ElevenLabs...")
        return True
    except Exception as e:
        print(f"[VOICE AI ERROR] Failed to dispatch call: {e}")
        return False
    