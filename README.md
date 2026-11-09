# Mimer Engine - Voice Agent & Telephony Platform

Enterprise AI voice and telephony automation for automated lead generation, instant lead qualification, and dynamic follow-up handling, built on [LiveKit Agents](https://livekit.io/).

## Overview

Mimer Engine provides real-time conversational AI assistants that handle inbound telephony and enterprise workflow automation. 

**Core Components & Status:**
- **Voice Agent Worker (`src/agent.py`)**: Manages conversational AI, speech-to-text, LLM reasoning, and Cartesia TTS (Freja, model `sonic-3.6`, ID: `bcdcad6d-4eb6-4a71-89fd-1ae2ce9f95d8`). **(Deployed live on LiveKit Cloud)**
- **Telephony Backend (`src/main.py`)**: FastAPI application processing incoming 46elks telephony webhooks and bridging calls into LiveKit rooms. **(Containerized via `Dockerfile.backend`, but the permanent 24/7 remote backend solution on Railway is pending implementation)**

## Quick Start
Install dependencies
pip install -r requirements.txt

Start FastAPI backend (Local testing)
uvicorn src.main:app --reload --port 8000

Start LiveKit agent worker (Local development)
python src/agent.py dev

Start ngrok tunnel for 46elks webhooks
ngrok http 8000
Required in `.env` :

- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` - LiveKit Cloud credentials
- `OPENAI_API_KEY` - OpenAI API key for LLM reasoning
- `CARTESIA_API_KEY` - Cartesia API key for voice synthesis

## Deployment Roadmap

### 1. LiveKit Cloud Agent (Completed)
The voice agent worker has been containerized with the root `Dockerfile` and registered to LiveKit Cloud:
lk cloud auth
lk agent create

### 2. Remote Backend & 46elks Integration (Pending)
The 24/7 remote backend solution is configured via `Dockerfile.backend` but has not yet been deployed to production:
1. Deploy the FastAPI backend to a PaaS provider like Railway using `Dockerfile.backend`.
2. Configure production environment variables (`OPENAI_API_KEY`, `CARTESIA_API_KEY`, `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`).
3. Update the 46elks dashboard Voice Webhook URL to point to your permanent public endpoint (e.g., `https://your-domain.up.railway.app/voice`) to achieve full 24/7 hands-free operation.