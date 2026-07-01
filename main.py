import os
import json
import asyncio
import urllib.request
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from agent import process_chat

async def keep_alive():
    while True:
        await asyncio.sleep(14 * 60) # 14 minutes
        url = os.getenv("RENDER_EXTERNAL_URL")
        if url:
            try:
                urllib.request.urlopen(f"{url}/health")
                print(f"Pinged {url}/health to keep service alive.")
            except Exception as e:
                print("Failed to ping self:", e)
        else:
            print("RENDER_EXTERNAL_URL not set, skipping keep-alive ping.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: spawn background task
    task = asyncio.create_task(keep_alive())
    yield
    # Shutdown: cancel task
    task.cancel()

app = FastAPI(lifespan=lifespan)

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

class Recommendation(BaseModel):
    name: str
    url: str
    test_type: str

class ChatResponse(BaseModel):
    reply: str
    recommendations: List[Recommendation]
    end_of_conversation: bool

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    # Convert Pydantic models to dicts
    messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]
    
    # Process through the agent
    response_data = process_chat(messages)
    
    # Ensure correct structure
    if "recommendations" not in response_data:
        response_data["recommendations"] = []
    
    return response_data
