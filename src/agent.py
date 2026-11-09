import os
import logging
from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli
from livekit.plugins import openai, silero, cartesia
from personas import PERSONA_REGISTRY

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mimer.agent")

server = AgentServer()

def parse_metadata(metadata_str: str) -> dict:
    data = {}
    if not metadata_str:
        return data
    for item in metadata_str.split("|"):
        if "=" in item:
            k, v = item.split("=", 1)
            data[k] = v
    return data

@server.rtc_session(agent_name=os.getenv("AGENT_NAME", "mimer-service-advisor"))
async def entrypoint(ctx: JobContext):
    logger.info(f"Ansluter agent till LiveKit-rum: {ctx.room.name}")

    metadata = parse_metadata(ctx.job.metadata)
    industry = metadata.get("industry", "default")
    customer_name = metadata.get("name", "Kunden")

    persona = PERSONA_REGISTRY.get(industry, PERSONA_REGISTRY["default"])
    logger.info(f"Loaded persona for industry: '{industry}' ('{persona['name']}')")

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=openai.STT(),
        llm=openai.LLM(model="gpt-4o"),
        tts=cartesia.TTS(
            api_key=os.environ.get("CARTESIA_API_KEY"),
            model="sonic-3.6",
            voice="bcdcad6d-4eb6-4a71-89fd-1ae2ce9f95d8"
        ),
    )

    agent = Agent(
        instructions=persona["system_prompt"]
    )

    await session.start(agent=agent, room=ctx.room)

    greeting = f"Hej {customer_name}! {persona['greeting'][0].lower() + persona['greeting'][1:]}"
    await session.generate_reply(instructions=greeting)

if __name__ == "__main__":
    cli.run_app(server)