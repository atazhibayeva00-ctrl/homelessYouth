# CHYP Backend Setup with uv

## Quick Start with uv

`uv` is a fast Python package installer. It's significantly faster than pip.

### Option 1: Automatic Setup (Recommended)

```bash
cd backend
./setup_uv.sh
```

### Option 2: Manual Setup

#### 1. Install uv (if not already installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or on macOS with Homebrew:
```bash
brew install uv
```

#### 2. Install dependencies

```bash
cd backend
uv pip install -r requirements.txt
```

#### 3. Set up environment variables

```bash
# Make sure .env file exists with your API keys
# It should already be configured with:
# - OPENAI_API_KEY
# - APIFY_API_KEY
```

#### 4. Run the application

**Option A: Gradio UI (Recommended for testing)**
```bash
python run_gradio.py
```
Opens at: http://localhost:7860

**Option B: FastAPI Server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Opens at: http://localhost:8000
API Docs: http://localhost:8000/docs

---

## What is uv?

`uv` is an extremely fast Python package installer and resolver, written in Rust. It's:
- 10-100x faster than pip
- Drop-in replacement for pip
- More reliable dependency resolution
- Better caching

Learn more: https://github.com/astral-sh/uv

---

## Troubleshooting

### "uv: command not found"
Install uv first:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### "Module not found" errors
Make sure you've installed dependencies:
```bash
uv pip install -r requirements.txt
```

### OpenAI API errors
Check that your `.env` file has a valid `OPENAI_API_KEY`:
```bash
cat .env | grep OPENAI_API_KEY
```

### Apify scraping errors
Check that your `.env` file has a valid `APIFY_API_KEY`:
```bash
cat .env | grep APIFY_API_KEY
```

---

## Project Structure

```
backend/
├── app/
│   ├── agents/
│   │   ├── intake_agent.py      # Agent 1: Intake Specialist
│   │   ├── scraper_agent.py     # Agent 2: Resource Scraper
│   │   ├── matcher_agent.py     # Agent 3: Resource Matcher
│   │   └── orchestrator.py      # Multi-agent coordinator
│   ├── core/
│   │   └── config.py            # Configuration
│   ├── schemas/
│   │   └── intake_schemas.py    # Data models
│   ├── gradio_ui.py             # Gradio chat interface
│   └── main.py                  # FastAPI application
├── requirements.txt             # Dependencies
├── run_gradio.py               # Launch Gradio UI
└── .env                        # Environment variables (DO NOT COMMIT)
```
