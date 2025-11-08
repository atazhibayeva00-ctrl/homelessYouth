# California Homeless Youth Project (CHYP) - AI-Powered Intake System

## Overview

The California Homeless Youth Project is building a trauma-informed, AI-powered intake system that transforms how youth experiencing homelessness access critical services. Our approach prioritizes empathy, agency, and dignity while leveraging AI to streamline resource navigation across housing, food, and education services.

## The Problem We're Solving

Youth experiencing homelessness face:
- **Fragmented systems**: Different agencies with disconnected databases
- **Repetitive trauma**: Retelling their story multiple times
- **Information barriers**: Complex legal jargon and unclear eligibility
- **Resource gaps**: Unaware of available services they qualify for
- **Navigation burden**: Full-time job to find and access help

## Our Solution

### Three Core Pillars

1. **Shelter** - Safe housing and emergency accommodations
2. **Food** - Nutrition assistance and meal programs
3. **Education** - School support and accommodations under McKinney-Vento

### Key Features (Planned)

- **Trauma-Informed Intake**: Conversational AI that adapts to each youth's comfort level
- **RAG-Powered Matching**: Semantic search matching youth needs to available resources
- **Voice AI Agent**: Automated calling to shelters/services on behalf of youth
- **Data Privacy & Control**: Youth-controlled data sharing with granular consent
- **Multi-Session Support**: Pause, resume, and edit responses anytime

---

## Tech Stack

### Frontend
- **React 18** with TypeScript
- **Vite** for fast development and building
- **Framer Motion** for smooth, calming animations
- **Axios** for API communication

### Backend
- **FastAPI** for high-performance async API
- **Python 3.11+**
- **SQLAlchemy** for database ORM
- **LangChain + OpenAI** for conversational AI and RAG
- **ChromaDB** for vector embeddings
- **Twilio** for voice agent calling
- **BeautifulSoup + Selenium** for resource scraping

---

## Project Structure

```
homelessYouth/
├── backend/
│   ├── app/
│   │   ├── api/           # API route handlers
│   │   ├── core/          # Configuration and settings
│   │   ├── models/        # Database models
│   │   ├── services/      # Business logic (RAG, voice agent, scraping)
│   │   └── main.py        # FastAPI application entry point
│   ├── requirements.txt   # Python dependencies
│   └── .env.example       # Environment variables template
│
└── frontend/
    ├── src/
    │   ├── components/    # Reusable UI components
    │   ├── pages/         # Page components (LandingPage, IntakeFlow, etc.)
    │   ├── services/      # API client services
    │   ├── types/         # TypeScript type definitions
    │   └── main.tsx       # React application entry point
    ├── package.json       # Node dependencies
    └── vite.config.ts     # Vite configuration
```

---

## Getting Started

### Prerequisites

- **Node.js 18+** and npm
- **Python 3.11+** and pip
- **PostgreSQL** (for production) or SQLite (for development)
- **OpenAI API Key** (for AI features)

### Installation

#### 1. Clone the repository

```bash
git clone <repository-url>
cd homelessYouth
```

#### 2. Set up the Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys
```

#### 3. Set up the Frontend

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at: **http://localhost:5173/**

#### 4. Start the Backend API

```bash
cd ../backend
source venv/bin/activate  # If not already activated

# Run the FastAPI server
python -m app.main
# Or use uvicorn directly:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**
API Documentation: **http://localhost:8000/docs**

---

## Development Workflow

### Frontend Development

```bash
cd frontend
npm run dev      # Start dev server with hot reload
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
```

### Backend Development

```bash
cd backend
source venv/bin/activate

# Run with auto-reload
uvicorn app.main:app --reload

# Run tests (when implemented)
pytest

# Format code
black app/
```

---

## Environment Variables

### Backend (.env)

```env
# Required
OPENAI_API_KEY=your_openai_api_key
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/chyp_intake

# Optional
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
DEEPGRAM_API_KEY=your_deepgram_key
SECRET_KEY=your_secret_key_for_jwt
```

### Frontend

Environment variables are automatically loaded from the backend proxy configuration.

---

## Design Principles

### Trauma-Informed Design

1. **Safety First**: Always visible "pause" and "skip" options
2. **Control & Agency**: Youth control their data and narrative
3. **Plain Language**: No jargon, friendly conversational tone
4. **Visual Calm**: Soft colors, gentle animations, uncluttered UI
5. **No Judgment**: Supportive messaging throughout

### Accessibility

- WCAG 2.1 AA compliant
- Keyboard navigation support
- Screen reader friendly
- Mobile-first responsive design
- High contrast mode support

---

## Roadmap

### Phase 1: Foundation (Current)
- [x] Landing page with three pillars
- [x] Trauma-aware design system
- [x] Basic FastAPI structure
- [ ] Database models for youth profiles
- [ ] Conversational intake flow

### Phase 2: AI Integration
- [ ] RAG system for resource matching
- [ ] LangChain integration for adaptive questioning
- [ ] ChromaDB vector store for semantic search
- [ ] Youth story → structured data extraction

### Phase 3: Resource Navigation
- [ ] Web scraping for California resources
- [ ] Resource database (shelters, food banks, schools)
- [ ] Real-time eligibility checking
- [ ] Multi-agency form generation

### Phase 4: Voice AI Agent
- [ ] Twilio integration for outbound calls
- [ ] Automated calling to resources
- [ ] Call summary and follow-up tracking
- [ ] Voicemail handling

### Phase 5: Data & Privacy
- [ ] Granular consent management
- [ ] Data sharing dashboard
- [ ] Encryption at rest and in transit
- [ ] HMIS integration (Homeless Management Information System)

---

## Contributing

We welcome contributions from developers, designers, social workers, and youth advocates!

### Areas where you can help:
- **Frontend**: React components, accessibility improvements
- **Backend**: API endpoints, RAG system, voice integration
- **Design**: UX improvements, trauma-informed patterns
- **Content**: Plain language guides, resource curation
- **Testing**: User testing with target demographic

---

## Resources & References

### Inspiration
- [Safe Place for Youth](https://www.safeplaceforyouth.org/youth)
- [2-1-1 Sacramento](https://www.211sacramento.org/)
- [WIN App - Orange County Law Alliance](https://oclawin.org/find-help/win-app-online/)

### Research
- [California Homeless Youth Project (CHYP)](https://www.library.ca.gov/crb/homeless-youth/)
- [Youth Count Data Hub](https://tinyurl.com/YouCountDataHub)
- McKinney-Vento Homeless Assistance Act

### Technical
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [Framer Motion](https://www.framer.com/motion/)

---

## License

[To be determined]

---

## Contact & Support

For questions, feedback, or collaboration inquiries:
- Email: [contact information]
- GitHub Issues: [repository issues page]

---

## Acknowledgments

This project is dedicated to all youth experiencing homelessness. Your resilience inspires this work.

Special thanks to:
- California State Library's Research Bureau
- Youth advocates and lived experience consultants
- Open source community contributors

---

**Remember**: This system is built WITH youth, not just FOR them. Every design decision centers their dignity, agency, and well-being.
