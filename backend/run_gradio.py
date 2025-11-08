"""
Launch script for CHYP Gradio Interface
"""
import sys
import os

# Add the parent directory to the path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.gradio_ui import ui

if __name__ == "__main__":
    print("🏠 Starting CHYP Intake System...")
    print("📱 Gradio interface will open in your browser")
    print("🌐 Access at: http://localhost:7860")
    print("\nPress Ctrl+C to stop\n")

    ui.launch(
        inbrowser=True,
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
