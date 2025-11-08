"""
Shared data schemas for the multi-agent system
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class IntakeData(BaseModel):
    """Structured intake data from Agent 1"""
    location: Dict[str, str] = Field(
        description="City and zip code",
        example={"city": "Sacramento", "zip_code": "95814"}
    )
    age: Optional[int] = Field(None, description="Youth's age")
    needs: Dict[str, Any] = Field(
        description="Shelter, food, education needs",
        example={
            "shelter": {"needed": True, "urgency": "tonight"},
            "food": {"needed": True},
            "education": {"needed": False}
        }
    )
    urgency: str = Field(
        description="tonight, this_week, planning_ahead",
        example="tonight"
    )
    demographics: Optional[Dict[str, Any]] = Field(
        None,
        description="School status, LGBTQ, etc"
    )
    safety: Dict[str, bool] = Field(
        default={"is_safe": True},
        description="Safety status"
    )
    has_transportation: Optional[bool] = Field(default=None)
    has_phone: Optional[bool] = Field(default=None)
    data_completeness: float = Field(
        default=0.0,
        description="Score from 0-1 indicating completeness"
    )


class ScrapedResource(BaseModel):
    """Resource from Agent 2"""
    name: str
    services: List[str] = Field(description="List of services offered")
    phone: str = Field(description="Contact phone number")
    address: str
    website: Optional[str] = None
    eligibility: List[str] = Field(
        default=[],
        description="Eligibility requirements"
    )
    hours: Optional[str] = Field(None, description="Hours of operation")
    current_availability: Optional[str] = Field(
        None,
        description="Immediate availability status"
    )
    distance_miles: Optional[float] = None


class MatchedResource(BaseModel):
    """Matched resource from Agent 3 with ranking"""
    name: str
    phone: str
    address: str
    fit_score: float = Field(
        description="Ranking score from 0-1",
        ge=0.0,
        le=1.0
    )
    reasoning: str = Field(
        description="Why this resource matches the youth's needs"
    )
    services_matched: List[str] = Field(
        description="Which services match their needs"
    )
    eligibility_met: bool = Field(
        default=True,
        description="Whether youth meets eligibility criteria"
    )
    distance_miles: Optional[float] = None
    urgency_match: bool = Field(
        default=True,
        description="Whether resource can meet urgency needs"
    )
    website: Optional[str] = None
    hours: Optional[str] = None


class AgentState(BaseModel):
    """Shared state across all agents"""
    # Input
    selected_pillars: List[str]
    conversation_history: List[Dict[str, str]] = []

    # Agent 1 output
    intake_data: Optional[IntakeData] = None
    intake_complete: bool = False

    # Agent 2 output
    scraped_resources: List[ScrapedResource] = []
    scraping_complete: bool = False

    # Agent 3 output
    matched_resources: List[MatchedResource] = []
    phone_numbers: List[str] = []

    # Workflow control
    current_agent: str = "intake"
    ready_for_calls: bool = False
    error: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True
