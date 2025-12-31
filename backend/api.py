"""
FastAPI Application
====================
REST API endpoints for the ESAAL Chatbot.

ENDPOINTS:
- GET  /            - Serve landing page
- POST /chat        - Send a message and get a response

CORS enabled for frontend integration.
"""

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import uvicorn

from chat_orchestrator import get_chat_orchestrator

# Frontend directory
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"


# Pydantic models for request/response
class ChatRequest(BaseModel):
    """Request body for chat endpoint."""
    session_id: str = Field(..., description="Unique session identifier")
    message: str = Field(..., description="User's message")
    language: Optional[str] = Field(default='en', description="Language code (en or ar)")


class ChatResponseModel(BaseModel):
    """Response from chat endpoint."""
    message: str
    intent: str
    sentiment: str
    confidence: float
    action_taken: Optional[str] = None
    sources: Optional[List[dict]] = None
    booking_state: Optional[str] = None
    collected_entities: Optional[dict] = None
    escalated: bool = False
    quick_options: Optional[List[dict]] = None  # Clickable options for services/dates/times


# Initialize FastAPI app
app = FastAPI(
    title="ESAAL Chatbot API",
    description="AI-powered customer service chatbot for ESAAL",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

# Initialize components
orchestrator = None


@app.on_event("startup")
async def startup_event():
    """Initialize components on startup."""
    global orchestrator
    print("🚀 Starting ESAAL Chatbot API...")
    orchestrator = get_chat_orchestrator()
    print("✅ All components initialized")


@app.get("/")
async def root():
    """Serve the landing page."""
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {
        "name": "ESAAL Chatbot API",
        "version": "1.0.0",
        "status": "running",
        "message": "Frontend not found. Access API at /docs"
    }


@app.post("/chat", response_model=ChatResponseModel)
async def chat(request: ChatRequest):
    """
    Send a message to the chatbot and receive a response.
    
    The chatbot will:
    - Classify intent (KB query, action, escalation)
    - Extract entities if booking
    - Generate an appropriate response
    - Log the interaction
    """
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Chatbot not initialized")
    
    try:
        response = orchestrator.chat(request.session_id, request.message, request.language)
        
        return ChatResponseModel(
            message=response.message,
            intent=response.intent,
            sentiment=response.sentiment,
            confidence=response.confidence,
            action_taken=response.action_taken,
            sources=response.sources,
            booking_state=response.booking_state,
            collected_entities=response.collected_entities,
            escalated=response.escalated,
            quick_options=response.quick_options
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Run with: python api.py
if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
