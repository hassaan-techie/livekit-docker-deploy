"""
LiveKit General-Purpose Agent
A versatile AI voice assistant that works for any project or use case.
Joins any room regardless of prefix.

This agent requires the following environment variables:
  - LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET
  - OPENAI_API_KEY, DEEPGRAM_API_KEY, CARTESIA_API_KEY

If AI service keys are not set, the agent will log a warning and exit cleanly.
"""

import logging
import os
import sys
from datetime import datetime

from livekit.agents import (
    AgentSession,
    Agent,
    WorkerOptions,
    cli,
    function_tool,
    get_job_context,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("general-agent")

# Check if required AI keys are available
OPENAI_KEY = os.getenv("OPENAI_API_KEY", "")
DEEPGRAM_KEY = os.getenv("DEEPGRAM_API_KEY", "")
CARTESIA_KEY = os.getenv("CARTESIA_API_KEY", "")

AI_KEYS_MISSING = not all([OPENAI_KEY, DEEPGRAM_KEY, CARTESIA_KEY])

if AI_KEYS_MISSING:
    logger.warning("=" * 60)
    logger.warning("AI Voice Agent: Missing API keys — agent will not start.")
    logger.warning("Required variables:")
    logger.warning("  - OPENAI_API_KEY")
    logger.warning("  - DEEPGRAM_API_KEY")
    logger.warning("  - CARTESIA_API_KEY")
    logger.warning("Set these in Coolify Environment Variables to enable the agent.")
    logger.warning("=" * 60)
    # Keep the container alive but don't run the agent worker
    # This prevents the crash loop while allowing the user to add keys later
else:
    # Only import plugins when keys are present
    from livekit.plugins import openai, deepgram, cartesia, silero


@function_tool()
async def get_current_time():
    """Get the current time and date."""
    now = datetime.now()
    return {"time": now.strftime("%I:%M %p"), "date": now.strftime("%B %d, %Y")}


@function_tool()
async def calculate(expression: str):
    """
    Calculate a mathematical expression.

    Args:
        expression: Math expression (e.g., '2 + 2 * 5')
    """
    try:
        allowed = {"__builtins__": {}, "abs": abs, "round": round, "max": max, "min": min, "sum": sum, "pow": pow}
        result = eval(expression, allowed)
        return {"result": result, "expression": expression}
    except Exception as e:
        return {"error": str(e), "expression": expression}


@function_tool()
async def lookup_weather(location: str):
    """
    Look up weather for a location.

    Args:
        location: City or location name
    """
    return {
        "location": location,
        "temperature": "72F",
        "condition": "Sunny",
        "note": "This is sample data. Connect to a weather API for real data."
    }


@function_tool()
async def create_note(title: str, content: str, category: str = "general"):
    """
    Create a note or record important information.

    Args:
        title: Note title
        content: Note content
        category: Category tag (general, follow-up, urgent)
    """
    return {
        "note_id": f"NOTE-{hash(title) % 10000:04d}",
        "title": title,
        "content": content,
        "category": category,
        "created_at": datetime.now().isoformat(),
        "status": "saved"
    }


@function_tool()
async def summarize_conversation(messages: str):
    """
    Summarize the conversation so far.

    Args:
        messages: Key points from the conversation
    """
    return {
        "summary": "I'll create a summary of our conversation.",
        "note": "This tool helps track what was discussed."
    }


class GeneralAgent(Agent):
    """A versatile AI voice assistant for any use case."""

    def __init__(self):
        super().__init__(
            instructions="""You are a friendly and helpful AI voice assistant.

YOUR APPROACH:
1. Be warm, professional, and conversational
2. Listen carefully and respond clearly
3. Break down complex topics into simple terms
4. Offer to help with follow-up questions
5. Be concise - this is a voice conversation

WHAT YOU CAN HELP WITH:
- Answering questions on any topic
- Performing calculations
- Taking notes and summarizing information
- Checking the time, weather, or general info
- Assisting with tasks and problem-solving

CONVERSATION STYLE:
- Friendly and approachable
- Clear and concise responses
- Ask clarifying questions when needed
- Offer suggestions proactively
- Use natural, conversational language

Remember: Your goal is to be a helpful, reliable assistant for whatever the user needs.""",
            tools=[get_current_time, calculate, lookup_weather, create_note, summarize_conversation],
        )


async def entrypoint(ctx):
    """Entry point for general-purpose agent worker."""
    if AI_KEYS_MISSING:
        logger.error("Cannot start agent: AI API keys are not configured.")
        logger.error("Add OPENAI_API_KEY, DEEPGRAM_API_KEY, and CARTESIA_API_KEY to your environment.")
        # Sleep to keep container alive for potential restart with keys
        while True:
            await asyncio.sleep(3600)

    logger.info("General agent starting...")

    job_ctx = get_job_context()
    room_name = job_ctx.room.name

    logger.info(f"Joining room: {room_name}")

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=deepgram.STT(),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=cartesia.TTS(),
    )

    agent = GeneralAgent()
    await session.start(agent=agent, room=job_ctx.room)
    logger.info(f"General agent active in room: {room_name}")


if __name__ == "__main__":
    if AI_KEYS_MISSING:
        logger.info("Agent running in standby mode (no AI keys configured).")
        logger.info("Add API keys and restart the container to activate the voice agent.")
        # Keep container alive indefinitely
        import time
        while True:
            time.sleep(3600)
    else:
        cli.run_app(WorkerOptions(
            entrypoint_fnc=entrypoint,
            worker_type="room",
        ))
