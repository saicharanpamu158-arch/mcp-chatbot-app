
import re
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from models import ChatRequest, ChatResponse


# MCP Weather Server Configuration
SERVERS = {
    "weather": StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
    )
}

sessions = {}


# MCP Server Connection
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with stdio_client(SERVERS["weather"]) as (
        read_stream,
        write_stream,
    ), ClientSession(read_stream, write_stream) as session:
        await session.initialize()
        sessions["weather"] = session
        yield


app = FastAPI(lifespan=lifespan)


# MCP Weather Agent Execution
async def run_agent(session, query):

    if "weather" not in query.lower():
        return "Currently, I can answer weather-related questions only.", []

    # Extract city name using Regex
    match = re.search(
        r"\b(?:in|for)\s+([a-zA-Z][a-zA-Z\s-]*?)(?:\s+(?:today|now|tomorrow))?\s*[?.!,]*$",
        query,
        re.IGNORECASE,
    )

    if not match:
        return "Please specify a city to check the weather.", []

    city = match.group(1).strip()

    # Call MCP Weather Tool
    result = await session.call_tool(
        "get_weather",
        arguments={"city": city},
    )

    answer = "\n".join(
        item.text
        for item in result.content
        if hasattr(item, "text")
    )

    return answer, ["get_weather"]


# FastAPI Chat Endpoint
@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):

    if req.server not in sessions:
        raise HTTPException(
            status_code=400,
            detail="Weather MCP server is not running.",
        )

    session = sessions[req.server]

    answer, tools_used = await run_agent(
        session,
        req.query,
    )

    return ChatResponse(
        answer=answer,
        tools_used=tools_used,
    )
