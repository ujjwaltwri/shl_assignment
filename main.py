import os
import json
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from agent import process_chat

app = FastAPI()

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
