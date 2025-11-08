#!/bin/bash
# Setup script for CHYP backend using uv

set -e

echo "🏠 CHYP Backend Setup with uv"
echo "=============================="

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed"
    echo "📥 Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "✅ uv installed successfully"
fi

echo ""
echo "📦 Installing Python dependencies with uv..."
cd "$(dirname "$0")"

# Install dependencies
uv pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To run the application:"
echo "   - Gradio UI: python run_gradio.py"
echo "   - FastAPI: uvicorn app.main:app --reload"
echo ""
