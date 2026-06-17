"""
LiveKit General-Purpose Agent
A versatile AI voice assistant that works for any project or use case.
Joins any room regardless of prefix.
"""

import logging
from datetime import datetime

from livekit.agents import (
    AgentSession,
    Agent,
    WorkerOptions,
    cli,
    function_tool,
    get_job_context,
)
from livekit.plugins import openai, deepgram, cartesia, silero

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("general-agent")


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
    cli.run_app(WorkerOptions(
        entrypoint_fnc=entrypoint,
        worker_type="room",
    ))
