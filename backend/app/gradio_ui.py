"""
Gradio Chat Interface for CHYP Multi-Agent Intake System
"""
import gradio as gr
from dotenv import load_dotenv
import asyncio
from typing import List, Tuple
import uuid

from app.agents.orchestrator import MultiAgentOrchestrator

print("\n" + "="*60)
print("🏠 CHYP GRADIO UI LOADING...")
print("="*60)

load_dotenv(override=True)
print("✅ Environment variables loaded")

# Initialize orchestrator
print("🔧 Initializing orchestrator...")
orchestrator = MultiAgentOrchestrator()
print("✅ Orchestrator initialized")
print("="*60 + "\n")

# Store conversation state
conversation_state = {
    "conversation_id": None,
    "selected_pillars": [],
    "intake_complete": False,
    "resources_shown": False
}


def start_intake(shelter: bool, food: bool, education: bool, not_sure: bool):
    """Start a new intake conversation based on selected pillars"""
    global conversation_state

    print("\n" + "="*50)
    print("🚀 START INTAKE CALLED")
    print(f"Selections: shelter={shelter}, food={food}, education={education}, not_sure={not_sure}")

    # Build selected pillars list
    pillars = []
    if not_sure:
        pillars = ["not-sure"]
    else:
        if shelter:
            pillars.append("shelter")
        if food:
            pillars.append("food")
        if education:
            pillars.append("education")

    print(f"📋 Selected pillars: {pillars}")

    if not pillars:
        print("❌ No pillars selected")
        return [("System", "Please select at least one option to continue.")], ""

    # Create new conversation
    conversation_id = str(uuid.uuid4())
    print(f"🆔 Conversation ID: {conversation_id}")

    try:
        result = orchestrator.start_conversation(
            conversation_id=conversation_id,
            selected_pillars=pillars
        )
        print(f"✅ Orchestrator response: {result}")
    except Exception as e:
        print(f"❌ Error starting conversation: {e}")
        import traceback
        traceback.print_exc()
        return [("System", f"Error: {str(e)}")], ""

    # Update state
    conversation_state["conversation_id"] = conversation_id
    conversation_state["selected_pillars"] = pillars
    conversation_state["intake_complete"] = False
    conversation_state["resources_shown"] = False
    print(f"💾 State updated: {conversation_state}")

    # Return initial greeting - format: (user_message, assistant_message)
    # First message has no user input, so use None
    chat_history = [(None, result["message"])]
    print(f"💬 Initial chat history: {chat_history}")
    print("="*50 + "\n")
    return chat_history, ""


def send_message(user_message: str, chat_history: List[Tuple[str, str]]):
    """Send a message and get response from intake agent"""
    global conversation_state

    print("\n" + "="*50)
    print("💬 SEND MESSAGE CALLED")
    print(f"User message: '{user_message}'")
    print(f"Current chat history length: {len(chat_history)}")
    print(f"Conversation ID: {conversation_state.get('conversation_id', 'None')}")

    if not conversation_state["conversation_id"]:
        print("❌ No conversation ID found")
        return chat_history + [(user_message, "Please start a new conversation first.")], ""

    if not user_message.strip():
        print("⚠️ Empty message, ignoring")
        return chat_history, ""

    print(f"🔄 Processing through orchestrator...")

    # Process message through orchestrator
    try:
        result = orchestrator.process_message(
            conversation_id=conversation_state["conversation_id"],
            user_message=user_message
        )
        print(f"✅ Orchestrator result: {result}")
    except Exception as e:
        print(f"❌ Error processing message: {e}")
        import traceback
        traceback.print_exc()
        return chat_history + [(user_message, f"Error: {str(e)}")], ""

    if "error" in result:
        print(f"❌ Error in result: {result['error']}")
        return chat_history + [(user_message, f"Error: {result['error']}")], ""

    # Add user message and agent response as a pair
    agent_response = result["message"]

    # Check if intake is complete
    if result.get("intake_complete") and result.get("ready_for_next_step"):
        conversation_state["intake_complete"] = True
        print("✅ Intake marked as complete")
        agent_response += "\n\n✅ **Intake complete!** Click 'Find Resources' to get matched resources."

    chat_history = chat_history + [(user_message, agent_response)]
    print(f"➕ Added exchange to history")
    print(f"💬 Final chat history length: {len(chat_history)}")
    print("="*50 + "\n")

    return chat_history, ""


async def find_resources(chat_history: List[Tuple[str, str]]):
    """Run scraper and matcher to find resources"""
    global conversation_state

    print("\n" + "="*50)
    print("🔍 FIND RESOURCES CALLED")
    print(f"Conversation ID: {conversation_state.get('conversation_id', 'None')}")
    print(f"Intake complete: {conversation_state.get('intake_complete', False)}")

    if not conversation_state["conversation_id"]:
        print("❌ No conversation ID")
        chat_history = chat_history + [(None, "Please start a conversation first.")]
        yield chat_history
        return

    if not conversation_state["intake_complete"]:
        print("⚠️ Intake not complete yet")
        chat_history = chat_history + [(None, "Please complete the intake conversation first.")]
        yield chat_history
        return

    # Show progress
    print("📋 Starting resource search...")
    chat_history = chat_history + [(None, "🔍 Searching for resources...")]
    yield chat_history

    # Run the pipeline
    try:
        print("🔄 Running orchestrator.complete_intake()...")
        result = await orchestrator.complete_intake(
            conversation_id=conversation_state["conversation_id"]
        )
        print(f"✅ Pipeline complete: {len(result.get('matched_resources', []))} resources found")
    except Exception as e:
        print(f"❌ Error in pipeline: {e}")
        import traceback
        traceback.print_exc()
        chat_history[-1] = (None, f"❌ Error: {str(e)}")
        yield chat_history
        return

    if "error" in result:
        print(f"❌ Error in result: {result['error']}")
        chat_history[-1] = (None, f"❌ Error: {result['error']}")
        yield chat_history
        return

    # Format matched resources
    matched_resources = result.get("matched_resources", [])
    phone_numbers = result.get("phone_numbers", [])

    if not matched_resources:
        chat_history[-1] = (None, "No resources found. Please try again.")
        yield chat_history
        return

    # Build resource display
    resource_text = "## 📋 Matched Resources\n\n"
    resource_text += f"Found **{len(matched_resources)}** resources ranked by fit score:\n\n"

    for i, resource in enumerate(matched_resources[:5], 1):
        fit_score = resource.get("fit_score", 0)
        fit_percent = int(fit_score * 100)

        # Emoji based on fit score
        if fit_score >= 0.8:
            emoji = "🟢"
        elif fit_score >= 0.6:
            emoji = "🟡"
        else:
            emoji = "🔴"

        resource_text += f"### {emoji} {i}. {resource.get('name', 'Unknown')} ({fit_percent}% match)\n\n"
        resource_text += f"**Phone:** {resource.get('phone', 'N/A')}\n\n"
        resource_text += f"**Address:** {resource.get('address', 'N/A')}\n\n"
        resource_text += f"**Services:** {', '.join(resource.get('services_matched', []))}\n\n"
        resource_text += f"**Why this matches:** {resource.get('reasoning', 'N/A')}\n\n"

        if resource.get('hours'):
            resource_text += f"**Hours:** {resource['hours']}\n\n"

        resource_text += "---\n\n"

    # Add phone numbers for voice agent
    if phone_numbers:
        resource_text += "## 📞 Phone Numbers for Voice Agent\n\n"
        for phone in phone_numbers:
            resource_text += f"- {phone}\n"

    chat_history[-1] = (None, resource_text)
    conversation_state["resources_shown"] = True
    print(f"✅ Resources displayed")
    yield chat_history


def clear_conversation():
    """Clear the current conversation and start a new one"""
    global conversation_state

    print("\n🔄 Clearing conversation...")
    if conversation_state["conversation_id"]:
        orchestrator.clear_conversation(conversation_state["conversation_id"])
        print(f"✅ Cleared conversation: {conversation_state['conversation_id']}")

    # Auto-restart a new conversation
    return init_conversation(), ""


def init_conversation():
    """Initialize conversation automatically with all pillars"""
    global conversation_state

    print("\n🔄 Auto-initializing conversation...")
    conversation_id = str(uuid.uuid4())
    pillars = ["shelter", "food", "education"]

    try:
        result = orchestrator.start_conversation(
            conversation_id=conversation_id,
            selected_pillars=pillars
        )

        conversation_state["conversation_id"] = conversation_id
        conversation_state["selected_pillars"] = pillars
        conversation_state["intake_complete"] = False
        conversation_state["resources_shown"] = False

        print(f"✅ Conversation initialized: {conversation_id}")
        return [(None, result["message"])]
    except Exception as e:
        print(f"❌ Error initializing: {e}")
        import traceback
        traceback.print_exc()
        return [(None, f"Error starting conversation: {str(e)}")]


# Build Gradio UI
with gr.Blocks(theme=gr.themes.Soft(primary_hue="blue")) as ui:
    gr.Markdown("""
    # 🏠 CHYP Intake System
    ## California Homeless Youth Project - AI-Powered Resource Matching

    Welcome! I'm here to help you find resources like shelter, food, and education support.
    Let's have a conversation about what you need.
    """)

    chatbot = gr.Chatbot(
        label="Conversation",
        height=500,
        type="tuples",
        value=init_conversation()  # Auto-start with greeting
    )

    with gr.Row():
        user_input = gr.Textbox(
            label="Your message",
            placeholder="Type your message here...",
            scale=4
        )
        send_button = gr.Button("Send", variant="primary", scale=1)

    with gr.Row():
        find_resources_button = gr.Button("🔍 Find Resources", variant="secondary", size="lg")
        clear_button = gr.Button("Clear Conversation", variant="stop")

    gr.Markdown("""
    ### How it works:
    1. **Have a conversation** - Answer questions at your own pace
    2. **Share what you're comfortable with** - Only what feels safe to share
    3. **Click 'Find Resources'** - When ready, we'll match you with resources
    4. **Get personalized matches** - Ranked resources with contact information
    """)

    # Event handlers
    send_button.click(
        fn=send_message,
        inputs=[user_input, chatbot],
        outputs=[chatbot, user_input]
    )

    user_input.submit(
        fn=send_message,
        inputs=[user_input, chatbot],
        outputs=[chatbot, user_input]
    )

    find_resources_button.click(
        fn=find_resources,
        inputs=[chatbot],
        outputs=[chatbot]
    )

    clear_button.click(
        fn=clear_conversation,
        inputs=[],
        outputs=[chatbot, user_input]
    )


if __name__ == "__main__":
    ui.launch(
        inbrowser=True,
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
