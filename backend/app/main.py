from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
import uuid

from app.agents.orchestrator import MultiAgentOrchestrator
from app.core.config import settings


# ===== Request/Response Models =====

class StartConversationRequest(BaseModel):
    """Request to start a new intake conversation"""
    selected_pillars: List[str] = Field(
        description="List of needs: shelter, food, education, or not-sure"
    )


class StartConversationResponse(BaseModel):
    """Response with conversation ID and initial greeting"""
    conversation_id: str
    message: str
    current_agent: str
    intake_complete: bool


class MessageRequest(BaseModel):
    """User message in ongoing conversation"""
    conversation_id: str
    message: str


class MessageResponse(BaseModel):
    """Agent response to user message"""
    conversation_id: str
    message: str
    intake_complete: bool
    intake_data: Optional[dict] = None
    ready_for_next_step: bool = False


class CompleteIntakeRequest(BaseModel):
    """Request to complete intake and run scraper/matcher"""
    conversation_id: str


class CompleteIntakeResponse(BaseModel):
    """Final matched resources and phone numbers"""
    conversation_id: str
    matched_resources: List[dict]
    phone_numbers: List[str]
    call_list: List[dict]
    ready_for_calls: bool


# ===== FastAPI App =====

app = FastAPI(
    title="CHYP Multi-Agent Intake API",
    description=(
        "AI-powered multi-agent system for homeless youth intake. "
        "Uses specialized agents for conversation, resource scraping, and matching."
    ),
    version="1.0.0",
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = MultiAgentOrchestrator()


# ===== Endpoints =====

@app.get("/health")
async def health_check() -> dict:
    """Health check endpoint"""
    return {
        "status": "ok",
        "version": "1.0.0",
        "agents": ["intake", "scraper", "matcher"]
    }


@app.post("/api/intake/start", response_model=StartConversationResponse)
async def start_conversation(request: StartConversationRequest):
    """
    Start a new intake conversation

    Creates a conversation ID and returns initial greeting based on selected pillars
    """
    try:
        conversation_id = str(uuid.uuid4())

        result = orchestrator.start_conversation(
            conversation_id=conversation_id,
            selected_pillars=request.selected_pillars
        )

        return StartConversationResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting conversation: {str(e)}")


@app.post("/api/intake/message", response_model=MessageResponse)
async def process_message(request: MessageRequest):
    """
    Process a user message in an ongoing conversation

    Agent 1 (Intake Specialist) extracts structured data and generates next question
    """
    try:
        result = orchestrator.process_message(
            conversation_id=request.conversation_id,
            user_message=request.message
        )

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        return MessageResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")


@app.post("/api/intake/complete", response_model=CompleteIntakeResponse)
async def complete_intake(request: CompleteIntakeRequest):
    """
    Complete intake and run full pipeline

    Runs Agent 2 (Scraper) and Agent 3 (Matcher) to find and rank resources
    Returns matched resources with phone numbers for voice agent
    """
    try:
        result = await orchestrator.complete_intake(
            conversation_id=request.conversation_id
        )

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        return CompleteIntakeResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error completing intake: {str(e)}")


@app.get("/api/resources/matched/{conversation_id}")
async def get_matched_resources(conversation_id: str, limit: int = 10):
    """
    Get matched resources for a conversation

    Returns ranked list of resources with fit scores
    """
    try:
        resources = orchestrator.get_matched_resources(
            conversation_id=conversation_id,
            limit=limit
        )

        return {
            "conversation_id": conversation_id,
            "resources": [r.dict() for r in resources],
            "count": len(resources)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching resources: {str(e)}")


@app.get("/api/conversation/{conversation_id}/state")
async def get_conversation_state(conversation_id: str):
    """
    Get current state of a conversation

    Useful for debugging or resuming conversations
    """
    state = orchestrator.get_conversation_state(conversation_id)

    if not state:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {
        "conversation_id": conversation_id,
        "current_agent": state.current_agent,
        "intake_complete": state.intake_complete,
        "scraping_complete": state.scraping_complete,
        "ready_for_calls": state.ready_for_calls,
        "error": state.error
    }


@app.delete("/api/conversation/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """
    Delete a conversation from memory

    Use for cleanup after intake is complete
    """
    orchestrator.clear_conversation(conversation_id)
    return {"message": "Conversation deleted", "conversation_id": conversation_id}


@app.get("/api/stats")
async def get_statistics():
    """
    Get system statistics

    Returns counts of active conversations and completed intakes
    """
    return orchestrator.get_statistics()

