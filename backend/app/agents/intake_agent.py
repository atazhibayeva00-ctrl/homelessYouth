"""
Agent 1: Intake Specialist
Conducts trauma-informed conversations and extracts structured data
"""
from typing import Dict, List
from openai import OpenAI
import json
from app.core.config import settings
from app.schemas.intake_schemas import IntakeData, AgentState


class IntakeSpecialistAgent:
    """
    Agent responsible for conducting intake conversations
    and extracting structured information
    """

    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    def process_conversation(self, state: AgentState) -> AgentState:
        """
        Process the conversation and extract intake data

        Returns:
            Updated state with intake_data and intake_complete flag
        """
        try:
            intake_data = self._extract_data(
                state.conversation_history,
                state.selected_pillars
            )

            is_complete = self._check_completeness(intake_data)

            state.intake_data = intake_data
            state.intake_complete = is_complete
            state.current_agent = "scraper" if is_complete else "intake"

            return state

        except Exception as e:
            state.error = f"Intake agent error: {str(e)}"
            return state

    def _extract_data(
        self,
        conversation: List[Dict[str, str]],
        selected_pillars: List[str]
    ) -> IntakeData:
        """
        Use OpenAI function calling to extract structured data
        """

        extraction_function = {
            "name": "extract_intake_data",
            "description": "Extract structured intake information",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"},
                            "zip_code": {"type": "string"}
                        }
                    },
                    "age": {"type": "integer"},
                    "needs": {
                        "type": "object",
                        "properties": {
                            "shelter": {
                                "type": "object",
                                "properties": {
                                    "needed": {"type": "boolean"},
                                    "urgency": {"type": "string"},
                                    "current_situation": {"type": "string"}
                                }
                            },
                            "food": {
                                "type": "object",
                                "properties": {"needed": {"type": "boolean"}}
                            },
                            "education": {
                                "type": "object",
                                "properties": {"needed": {"type": "boolean"}}
                            }
                        }
                    },
                    "urgency": {"type": "string"},
                    "safety": {
                        "type": "object",
                        "properties": {"is_safe": {"type": "boolean"}}
                    },
                    "has_transportation": {"type": "boolean"},
                    "has_phone": {"type": "boolean"},
                    "data_completeness": {"type": "number"}
                },
                "required": ["location", "needs", "urgency", "data_completeness"]
            }
        }

        system_prompt = f"""Extract structured information from this intake conversation.
Youth selected help with: {', '.join(selected_pillars)}

Calculate data_completeness score (0.0 to 1.0):
- 0.2: Has location (city)
- 0.4: + Has urgency level
- 0.6: + Has age
- 0.7: + Has safety status
- 0.85: + Has detailed needs (shelter situation/urgency) OR transportation info
- 1.0: Has all of the above

Be conservative - only mark data_completeness >= 0.7 when you have at least 5 pieces of information."""

        messages = [{"role": "system", "content": system_prompt}] + conversation

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            functions=[extraction_function],
            function_call={"name": "extract_intake_data"}
        )

        function_call = response.choices[0].message.function_call
        extracted_data = json.loads(function_call.arguments)

        return IntakeData(**extracted_data)

    def _check_completeness(self, data: IntakeData) -> bool:
        """
        Check if we have enough data to find good resources
        Requires at least 5 key pieces of information
        """
        print(f"\n🔍 CHECKING COMPLETENESS")
        print(f"   Data completeness score: {data.data_completeness}")

        # Count how many key pieces of information we have
        info_count = 0

        # 1. Location (city)
        has_location = data.location.get("city") is not None
        if has_location:
            info_count += 1
            print(f"   ✅ Location: {data.location.get('city')}")
        else:
            print(f"   ❌ Location: Missing")

        # 2. Age
        has_age = data.age is not None
        if has_age:
            info_count += 1
            print(f"   ✅ Age: {data.age}")
        else:
            print(f"   ❌ Age: Missing")

        # 3. Urgency
        has_urgency = data.urgency is not None and data.urgency != ""
        if has_urgency:
            info_count += 1
            print(f"   ✅ Urgency: {data.urgency}")
        else:
            print(f"   ❌ Urgency: Missing")

        # 4. Safety status
        has_safety = data.safety.get("is_safe") is not None
        if has_safety:
            info_count += 1
            print(f"   ✅ Safety: {data.safety.get('is_safe')}")
        else:
            print(f"   ❌ Safety: Missing")

        # 5. Detailed needs (at least one with details)
        if data.needs.get("shelter", {}).get("needed"):
            has_situation = data.needs["shelter"].get("current_situation") is not None
            has_shelter_urgency = data.needs["shelter"].get("urgency") is not None
            if has_situation or has_shelter_urgency:
                info_count += 1
                print(f"   ✅ Shelter details: situation={has_situation}, urgency={has_shelter_urgency}")
            else:
                print(f"   ⚠️  Shelter needs specified but missing details")
        elif data.needs.get("food", {}).get("needed") or data.needs.get("education", {}).get("needed"):
            # At least they specified food or education
            print(f"   ⚠️  Basic needs specified (food/education) but not detailed")

        # 6. Transportation
        if data.has_transportation is not None:
            info_count += 1
            print(f"   ✅ Transportation: {data.has_transportation}")
        else:
            print(f"   ❌ Transportation: Missing")

        print(f"\n   📊 Information pieces collected: {info_count}/6")
        print(f"   📊 Data completeness score: {data.data_completeness}")

        # Need at least 5 pieces of information AND completeness >= 0.7
        is_complete = info_count >= 5 and data.data_completeness >= 0.7

        print(f"   {'✅' if is_complete else '❌'} Intake complete: {is_complete}\n")
        return is_complete
