# CHYP Multi-Agent System Architecture

## Overview

This system uses a **multi-agent architecture** where specialized AI agents work together to process youth intake, find resources, and match them to needs.

```
┌──────────────────────────────────────────────────────────────┐
│                      USER INPUT                               │
│           (Landing Page → Selected Pillars)                   │
└─────────────────────┬────────────────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────────────────┐
│  AGENT 1: Intake Specialist                                   │
│  - Conducts trauma-informed conversation                      │
│  - Asks adaptive questions                                    │
│  - Extracts structured data using OpenAI function calling    │
│  Output: IntakeData {location, age, needs, urgency, etc}     │
└─────────────────────┬────────────────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────────────────┐
│  AGENT 2: Resource Scraper (Apify-powered)                   │
│  - Takes IntakeData                                           │
│  - Scrapes websites using Apify actor                        │
│  - Structures scraped data using LLM                         │
│  Output: ScrapedResource[] {name, services, phone, etc}      │
└─────────────────────┬────────────────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────────────────┐
│  AGENT 3: Resource Matcher                                   │
│  - Compares IntakeData vs ScrapedResources                   │
│  - Ranks resources by fit_score                              │
│  - Extracts phone numbers                                     │
│  Output: MatchedResource[] + phone_numbers[]                 │
└─────────────────────┬────────────────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────────────────┐
│              RESOURCE MATCHER UI                             │
│  - Beautiful ranked list of resources                         │
│  - Fit scores & reasoning displayed                          │
│  - Phone numbers ready for voice agent                       │
└──────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **FastAPI**: Web framework
- **OpenAI GPT-4**: Conversational AI & data extraction
- **Apify**: Web scraping service (Actor ID: l7auNT3I30CssRrvO)
- **Pydantic**: Data validation & schemas

### Frontend
- **React + TypeScript**: UI framework
- **Framer Motion**: Animations
- **Vite**: Build tool

## Agent Details

### Agent 1: IntakeSpecialistAgent
**File**: `backend/app/agents/intake_agent.py`

**Purpose**: Conducts trauma-informed intake conversations

**Key Methods**:
- `process_conversation()`: Main entry point
- `_extract_data()`: Uses OpenAI function calling
- `_check_completeness()`: Validates minimum required data

**Output**: `IntakeData` schema with location, needs, urgency, etc.

---

### Agent 2: ResourceScraperAgent
**File**: `backend/app/agents/scraper_agent.py`

**Purpose**: Finds and scrapes relevant resources using Apify

**Key Methods**:
- `process()`: Main entry point
- `_scrape_resources()`: Calls Apify actor
- `_structure_resources()`: Uses LLM to extract structured data
- `_get_fallback_resources()`: Provides mock data if scraping fails

**Apify Configuration**:
- Actor ID: `l7auNT3I30CssRrvO`
- Searches for shelter, food, education resources
- Scrapes URL: https://211.my.site.com/s/ (211 Community Resource Directory)

**Output**: `ScrapedResource[]` with name, services, phone, address, etc.

---

### Agent 3: ResourceMatcherAgent
**File**: `backend/app/agents/matcher_agent.py` (to be created)

**Purpose**: Matches scraped resources to youth needs and ranks by fit

**Key Methods** (planned):
- `process()`: Main entry point
- `_score_resource()`: Uses LLM to calculate fit_score
- `_rank_resources()`: Sorts by fit_score
- `_extract_phone_numbers()`: Pulls phone numbers for voice agent

**Output**:
- `MatchedResource[]` with fit_score, reasoning, phone
- `phone_numbers[]` ready for Twilio voice agent

---

## Data Schemas

**Location**: `backend/app/schemas/intake_schemas.py`

### IntakeData
```python
{
  "location": {"city": "Sacramento", "zip_code": "95814"},
  "age": 18,
  "needs": {
    "shelter": {"needed": True, "urgency": "tonight"},
    "food": {"needed": True},
    "education": {"needed": False}
  },
  "urgency": "tonight",
  "safety": {"is_safe": True},
  "has_transportation": False,
  "data_completeness": 0.85
}
```

### ScrapedResource
```python
{
  "name": "Sacramento Youth Shelter",
  "services": ["emergency shelter", "meals", "case management"],
  "phone": "(916) 555-0100",
  "address": "123 Main St, Sacramento",
  "website": "https://example.com",
  "eligibility": ["Ages 16-24"],
  "hours": "24/7"
}
```

### MatchedResource
```python
{
  "name": "Sacramento Youth Shelter",
  "phone": "(916) 555-0100",
  "fit_score": 0.92,
  "reasoning": "Provides immediate shelter for 18-24 year olds...",
  "services_matched": ["emergency shelter", "meals"],
  "eligibility_met": True,
  "urgency_match": True
}
```

## Workflow

1. **User Journey**:
   - Lands on welcome page → Selects pillars (shelter/food/education)
   - Enters chat → Converses with Agent 1
   - Agent 1 extracts structured data
   - Agent 2 scrapes resources (Apify)
   - Agent 3 matches & ranks resources
   - User sees ranked list with phone numbers
   - Voice agent calls resources (future)

2. **API Flow**:
```
POST /api/intake/start
  → Create conversation_id
  → Return initial greeting

POST /api/intake/message
  → Process user message
  → Extract data with Agent 1
  → Return response + extracted_data

POST /api/intake/complete
  → Trigger Agent 2 (scraping)
  → Trigger Agent 3 (matching)
  → Return matched_resources + phone_numbers

GET /api/resources/matched
  → Return ranked resources for UI
```

## Environment Variables

```env
# Required
OPENAI_API_KEY=sk-proj-...
APIFY_API_KEY=your_apify_key

# Optional
TWILIO_ACCOUNT_SID=...  # For voice agent
TWILIO_AUTH_TOKEN=...
```

## Next Steps

1. ✅ Agent 1: Intake Specialist (Complete)
2. ✅ Agent 2: Resource Scraper with Apify (Complete)
3. ⏳ Agent 3: Resource Matcher (In Progress)
4. ⏳ Orchestrator: Manage agent workflow
5. ⏳ API Endpoints: FastAPI routes
6. ⏳ Frontend UI: Resource matcher with rankings
7. ⏳ Voice Agent: Twilio integration

## Development Commands

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## File Structure

```
homelessYouth/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── intake_agent.py         ✅ Complete
│   │   │   ├── scraper_agent.py        ✅ Complete
│   │   │   ├── matcher_agent.py        ⏳ Next
│   │   │   └── orchestrator.py         ⏳ Next
│   │   ├── schemas/
│   │   │   └── intake_schemas.py       ✅ Complete
│   │   ├── core/
│   │   │   └── config.py               ✅ Complete
│   │   └── main.py
│   ├── requirements.txt                ✅ Complete
│   └── .env                            ✅ Complete
└── frontend/
    └── src/
        └── pages/
            └── LandingPage.tsx         ✅ Complete
```
