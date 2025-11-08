"""
Multi-Agent Orchestrator
Coordinates the workflow between Intake, Scraper, and Matcher agents
"""
from typing import Dict, List, Optional
from app.schemas.intake_schemas import AgentState, MatchedResource
from app.agents.intake_agent import IntakeSpecialistAgent
from app.agents.scraper_agent import ResourceScraperAgent
from app.agents.matcher_agent import ResourceMatcherAgent


class MultiAgentOrchestrator:
    """
    Orchestrates the multi-agent workflow for CHYP intake system

    Workflow:
    1. Intake Agent: Extracts structured data from conversation
    2. Scraper Agent: Finds and scrapes relevant resources
    3. Matcher Agent: Ranks resources and extracts phone numbers
    """

    def __init__(self):
        self.intake_agent = IntakeSpecialistAgent()
        self.scraper_agent = ResourceScraperAgent()
        self.matcher_agent = ResourceMatcherAgent()

        # Store active conversations
        self.conversations: Dict[str, AgentState] = {}

    def start_conversation(
        self,
        conversation_id: str,
        selected_pillars: List[str]
    ) -> Dict[str, any]:
        """
        Initialize a new conversation

        Args:
            conversation_id: Unique identifier for this conversation
            selected_pillars: List of needs (shelter, food, education)

        Returns:
            Initial greeting message
        """
        # Create initial state
        state = AgentState(
            selected_pillars=selected_pillars,
            conversation_history=[],
            current_agent="intake"
        )

        self.conversations[conversation_id] = state

        # Generate personalized greeting
        pillars_text = self._format_pillars(selected_pillars)
        greeting = f"""Hi! I'm here to help you find {pillars_text}.

I'll ask you a few questions so I can connect you with the best resources. We can go at your pace, and you only need to share what you're comfortable with.

To start, can you tell me what city you're currently in?"""

        # Add greeting to conversation history
        state.conversation_history.append({
            "role": "assistant",
            "content": greeting
        })

        return {
            "conversation_id": conversation_id,
            "message": greeting,
            "current_agent": "intake",
            "intake_complete": False
        }

    def process_message(
        self,
        conversation_id: str,
        user_message: str
    ) -> Dict[str, any]:
        """
        Process a user message and run appropriate agent

        Args:
            conversation_id: Conversation identifier
            user_message: User's message text

        Returns:
            Agent response and updated state info
        """
        if conversation_id not in self.conversations:
            return {
                "error": "Conversation not found. Please start a new conversation."
            }

        state = self.conversations[conversation_id]

        # Add user message to history
        state.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Run intake agent to process conversation
        state = self.intake_agent.process_conversation(state)

        if state.error:
            return {"error": state.error}

        # Generate response
        if state.intake_complete:
            response_message = """Thank you for sharing that with me. I have everything I need.

I'm now searching for resources that can help you. This will just take a moment..."""

            state.conversation_history.append({
                "role": "assistant",
                "content": response_message
            })

            return {
                "conversation_id": conversation_id,
                "message": response_message,
                "intake_complete": True,
                "intake_data": state.intake_data.dict() if state.intake_data else None,
                "ready_for_next_step": True
            }
        else:
            # Generate next question based on what's missing
            next_question = self._generate_next_question(state)

            state.conversation_history.append({
                "role": "assistant",
                "content": next_question
            })

            return {
                "conversation_id": conversation_id,
                "message": next_question,
                "intake_complete": False,
                "intake_data": state.intake_data.dict() if state.intake_data else None
            }

    async def complete_intake(
        self,
        conversation_id: str
    ) -> Dict[str, any]:
        """
        Run the complete pipeline: Scraper → Matcher

        Args:
            conversation_id: Conversation identifier

        Returns:
            Matched resources and phone numbers
        """
        if conversation_id not in self.conversations:
            return {"error": "Conversation not found"}

        state = self.conversations[conversation_id]

        if not state.intake_complete:
            return {"error": "Intake not complete"}

        try:
            # Step 1: Run scraper agent
            state = await self.scraper_agent.process(state)

            if state.error:
                return {"error": f"Scraping failed: {state.error}"}

            # Step 2: Run matcher agent
            state = self.matcher_agent.process(state)

            if state.error:
                return {"error": f"Matching failed: {state.error}"}

            # Return results
            return {
                "conversation_id": conversation_id,
                "matched_resources": [r.dict() for r in state.matched_resources],
                "phone_numbers": state.phone_numbers,
                "call_list": self.matcher_agent.get_call_list(state),
                "ready_for_calls": state.ready_for_calls
            }

        except Exception as e:
            return {"error": f"Pipeline error: {str(e)}"}

    def get_conversation_state(
        self,
        conversation_id: str
    ) -> Optional[AgentState]:
        """Get current state of a conversation"""
        return self.conversations.get(conversation_id)

    def get_matched_resources(
        self,
        conversation_id: str,
        limit: int = 10
    ) -> List[MatchedResource]:
        """Get matched resources for a conversation"""
        state = self.conversations.get(conversation_id)
        if not state:
            return []

        return state.matched_resources[:limit]

    def _format_pillars(self, pillars: List[str]) -> str:
        """Format pillar list into readable text"""
        pillar_names = {
            "shelter": "shelter",
            "food": "food",
            "education": "education support"
        }

        formatted = [pillar_names.get(p, p) for p in pillars if p != "not-sure"]

        if len(formatted) == 0:
            return "support"
        elif len(formatted) == 1:
            return formatted[0]
        elif len(formatted) == 2:
            return f"{formatted[0]} and {formatted[1]}"
        else:
            return f"{', '.join(formatted[:-1])}, and {formatted[-1]}"

    def _generate_next_question(self, state: AgentState) -> str:
        """
        Generate an appropriate follow-up question based on what data is missing
        """
        intake_data = state.intake_data

        if not intake_data:
            return "Can you tell me what city you're currently in?"

        # Check what's missing
        has_location = intake_data.location.get("city") is not None
        has_age = intake_data.age is not None
        has_urgency = intake_data.urgency is not None
        has_safety = intake_data.safety.get("is_safe") is not None

        # Priority order for questions
        if not has_location:
            return "What city are you currently in?"

        if not has_urgency:
            if "shelter" in [p for p in state.selected_pillars if p != "not-sure"]:
                return "Do you need shelter tonight, or are you planning for later?"
            else:
                return "How soon do you need help? Is this urgent for today?"

        if not has_age:
            return "How old are you? This helps me find resources specifically for youth."

        if not has_safety:
            return "Are you currently in a safe place?"

        # If we have basics, ask about specifics
        if "shelter" in state.selected_pillars:
            shelter_details = intake_data.needs.get("shelter", {})
            if not shelter_details.get("current_situation"):
                return "Can you tell me a bit about your current living situation?"

        # Check transportation
        if intake_data.has_transportation is None:
            return "Do you have a way to get to resources, or do you need something nearby?"

        # Default: we should have enough
        return "Thank you. I think I have enough information to help you find resources."

    def clear_conversation(self, conversation_id: str):
        """Remove a conversation from memory"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]

    def get_statistics(self) -> Dict[str, any]:
        """Get statistics about conversations"""
        total = len(self.conversations)
        completed = sum(1 for s in self.conversations.values() if s.ready_for_calls)

        return {
            "total_conversations": total,
            "completed_intakes": completed,
            "active_conversations": total - completed
        }
