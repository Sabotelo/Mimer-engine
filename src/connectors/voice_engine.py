import os
import logging
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT_DIR / ".env", override=True)

logger = logging.getLogger("mimer.voice")

LIVEKIT_URL = os.getenv("LIVEKIT_URL")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
AGENT_NAME = os.getenv("AGENT_NAME", "mimer-service-advisor")

async def trigger_outbound_voice_call(
    phone_number: str, 
    name: str, 
    industry: str, 
    custom_notes: str = None
) -> bool:
    """
    Triggers a real Agent Dispatch on LiveKit Cloud, passing dynamic 
    industry and lead metadata into the room.
    """
    room_name = f"mimer-call-{phone_number.replace('+', '')}"

    if not LIVEKIT_URL or not LIVEKIT_API_KEY:
        print(f"\n[VOICE AI DRY-RUN] Outbound call queued for {name} ({phone_number}) - Industry: {industry}")
        return True

    try:
        from livekit import api

        lkapi = api.LiveKitAPI(
            url=LIVEKIT_URL,
            api_key=LIVEKIT_API_KEY,
            api_secret=LIVEKIT_API_SECRET
        )

        # 1. Buntpacka lead-infon (namn, bransch, anteckningar) till en textsträng
        clean_industry = industry.lower().strip() if industry else "default"
        call_metadata = f"name={name}|industry={clean_industry}|notes={custom_notes or 'None'}"

        logger.info(f"Dispatching agent {AGENT_NAME} to room {room_name} with metadata: {call_metadata}")

        # 2. Skicka med metadata i dispatchen till LiveKit Cloud
        dispatch = await lkapi.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name=AGENT_NAME,
                room=room_name,
                metadata=call_metadata
            )
        )

        print(f"\n[LIVEKIT CLOUD DISPATCH SUCCESS] Room: {room_name} | Industry: {clean_industry} | Dispatch ID: {dispatch.id}")

        await lkapi.aclose()
        return True

    except Exception as e:
        print(f"\n[LIVEKIT CLOUD ERROR] Failed to connect: {e}")
        return False