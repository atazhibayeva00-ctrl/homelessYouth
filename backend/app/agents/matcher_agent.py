"""
Agent 3: Resource Matcher
Matches scraped resources to youth needs and ranks by fit score
"""
from typing import List, Dict, Any
from openai import OpenAI
import json
from app.core.config import settings
from app.schemas.intake_schemas import (
    IntakeData,
    ScrapedResource,
    MatchedResource,
    AgentState
)


class ResourceMatcherAgent:
    """
    Agent responsible for matching resources to youth needs,
    calculating fit scores, and extracting phone numbers
    """

    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    def process(self, state: AgentState) -> AgentState:
        """
        Match and rank resources based on intake data

        Returns:
            Updated state with matched_resources and phone_numbers
        """
        try:
            intake_data = state.intake_data
            scraped_resources = state.scraped_resources

            if not intake_data or not scraped_resources:
                state.error = "Missing intake data or scraped resources"
                return state

            # Score and rank each resource
            matched_resources = []
            for resource in scraped_resources:
                matched = self._score_resource(intake_data, resource)
                if matched:
                    matched_resources.append(matched)

            # Sort by fit_score descending
            matched_resources.sort(key=lambda x: x.fit_score, reverse=True)

            # Extract phone numbers for voice agent
            phone_numbers = self._extract_phone_numbers(matched_resources)

            state.matched_resources = matched_resources
            state.phone_numbers = phone_numbers
            state.ready_for_calls = True
            state.current_agent = "complete"

            return state

        except Exception as e:
            state.error = f"Matcher agent error: {str(e)}"
            return state

    def _score_resource(
        self,
        intake_data: IntakeData,
        resource: ScrapedResource
    ) -> MatchedResource:
        """
        Use LLM to calculate fit_score for a resource
        """
        try:
            # Build context about the youth's needs
            needs_summary = self._build_needs_summary(intake_data)

            # Build resource info
            resource_info = f"""
Resource: {resource.name}
Services: {', '.join(resource.services)}
Eligibility: {', '.join(resource.eligibility) if resource.eligibility else 'Not specified'}
Hours: {resource.hours or 'Not specified'}
Address: {resource.address}
Phone: {resource.phone}
"""

            # Create scoring prompt
            prompt = f"""You are matching a homeless youth to resources. Calculate a fit_score from 0.0 to 1.0.

YOUTH NEEDS:
{needs_summary}

RESOURCE AVAILABLE:
{resource_info}

Scoring criteria:
1. Services match (0.4 weight): Does this resource provide the services the youth needs?
2. Eligibility (0.3 weight): Does the youth meet eligibility requirements?
3. Urgency match (0.2 weight): Can they access this resource with their urgency level?
4. Accessibility (0.1 weight): Transportation, hours, location

Return ONLY valid JSON:
{{
  "fit_score": 0.85,
  "reasoning": "Brief explanation of why this is a good/bad match",
  "services_matched": ["service1", "service2"],
  "eligibility_met": true,
  "urgency_match": true
}}"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )

            # Extract JSON from response
            content = response.choices[0].message.content
            start = content.find('{')
            end = content.rfind('}') + 1
            json_str = content[start:end] if start != -1 else content

            scoring_data = json.loads(json_str)

            # Create MatchedResource
            return MatchedResource(
                name=resource.name,
                phone=resource.phone,
                address=resource.address,
                fit_score=scoring_data.get("fit_score", 0.0),
                reasoning=scoring_data.get("reasoning", ""),
                services_matched=scoring_data.get("services_matched", []),
                eligibility_met=scoring_data.get("eligibility_met", True),
                urgency_match=scoring_data.get("urgency_match", True),
                distance_miles=resource.distance_miles,
                website=resource.website,
                hours=resource.hours
            )

        except Exception as e:
            print(f"Error scoring resource {resource.name}: {e}")
            # Return a basic match with low score on error
            return MatchedResource(
                name=resource.name,
                phone=resource.phone,
                address=resource.address,
                fit_score=0.5,
                reasoning="Unable to calculate detailed score",
                services_matched=resource.services[:2],
                eligibility_met=True,
                urgency_match=False,
                website=resource.website,
                hours=resource.hours
            )

    def _build_needs_summary(self, intake_data: IntakeData) -> str:
        """Build a readable summary of youth's needs"""
        summary_parts = []

        # Location
        city = intake_data.location.get("city", "Unknown")
        summary_parts.append(f"Location: {city}")

        # Age
        if intake_data.age:
            summary_parts.append(f"Age: {intake_data.age}")

        # Needs
        needs = []
        if intake_data.needs.get("shelter", {}).get("needed"):
            urgency = intake_data.needs["shelter"].get("urgency", intake_data.urgency)
            needs.append(f"Shelter (urgency: {urgency})")
        if intake_data.needs.get("food", {}).get("needed"):
            needs.append("Food")
        if intake_data.needs.get("education", {}).get("needed"):
            needs.append("Education support")

        if needs:
            summary_parts.append(f"Needs: {', '.join(needs)}")

        # Urgency
        summary_parts.append(f"Overall urgency: {intake_data.urgency}")

        # Transportation
        if not intake_data.has_transportation:
            summary_parts.append("No transportation - needs nearby resources")

        # Safety
        if not intake_data.safety.get("is_safe", True):
            summary_parts.append("URGENT: Safety concern")

        # Demographics
        if intake_data.demographics:
            demo_info = []
            if intake_data.demographics.get("lgbtq"):
                demo_info.append("LGBTQ+")
            if intake_data.demographics.get("in_school") is False:
                demo_info.append("Not currently in school")
            if demo_info:
                summary_parts.append(f"Demographics: {', '.join(demo_info)}")

        return "\n".join(summary_parts)

    def _extract_phone_numbers(
        self,
        matched_resources: List[MatchedResource]
    ) -> List[str]:
        """
        Extract clean phone numbers for voice agent
        Only include resources with fit_score >= 0.6
        """
        phone_numbers = []

        for resource in matched_resources:
            # Only include high-quality matches
            if resource.fit_score >= 0.6 and resource.phone:
                # Clean phone number (remove formatting if needed)
                phone = resource.phone.strip()
                if phone and phone not in phone_numbers:
                    phone_numbers.append(phone)

        return phone_numbers

    def get_top_matches(
        self,
        state: AgentState,
        limit: int = 5
    ) -> List[MatchedResource]:
        """
        Get top N matched resources
        """
        return state.matched_resources[:limit]

    def get_call_list(self, state: AgentState) -> List[Dict[str, Any]]:
        """
        Get formatted call list for voice agent with all necessary info
        """
        call_list = []

        for resource in state.matched_resources:
            if resource.fit_score >= 0.6 and resource.phone:
                call_list.append({
                    "name": resource.name,
                    "phone": resource.phone,
                    "fit_score": resource.fit_score,
                    "services": resource.services_matched,
                    "address": resource.address,
                    "reasoning": resource.reasoning
                })

        return call_list
