"""
MoodMate — Chat API Routes (Powered by Gemini API)
POST /api/chat/send       — Send a message, get Gemini response
GET  /api/chat/history    — Fetch chat history
DELETE /api/chat/history  — Clear chat history
POST /api/chat/mood       — Handle mood button click
"""

import json
from flask import Blueprint, request, jsonify, session, current_app
from database.db import db, ChatMessage
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

chat_bp = Blueprint("chat", __name__)

def get_gemini_client():
    """Initializes the Gemini client using the key from Flask application config."""
    api_key = current_app.config.get("GEMINI_API_KEY")
    return genai.Client(api_key=api_key)

def get_or_create_stage():
    """Track conversation stage in server session for backwards compatibility."""
    return session.get("chat_stage", "greeting")

def set_stage(stage: str):
    session["chat_stage"] = stage
    session.modified = True


@chat_bp.route("/send", methods=["POST"])
def send_message():
    """
    Receive user message, query Gemini API using a structured JSON schema,
    persist messages, and return the dynamic bot response.
    """
    data = request.get_json(silent=True) or {}
    user_text = (data.get("message") or "").strip()

    if not user_text:
        return jsonify({"error": "Message cannot be empty"}), 400

    stage = get_or_create_stage()
    client = get_gemini_client()

    # Fixed Schema: Removed "str | None" union since Gemini API doesn't support it natively
    class ChatResponseSchema(BaseModel):
        text: str = Field(description="The empathetic, conversational response text to the user.")
        intent: str = Field(description="The matching classification string for this text.")
        quick_replies: list[str] = Field(description="A list of 2-3 short interactive reply strings for buttons.")
        mood_to_log: str = Field(description="If the user stated an explicit mood, write it here (e.g., 'low', 'great'). Otherwise write 'none'.")
        show_mood_picker: bool = Field(description="True if we need to explicitly show the mood button array.")

    # Setting up MoodMate's supportive persona boundaries
    system_instruction = (
        "You are MoodMate, a compassionate, empathetic, and supportive mental wellness chatbot assistant. "
        "Provide gentle listening, grounding techniques, and positive reinforcement. "
        "Keep your responses brief, warm, and highly conversational. "
        "If a user expresses severe crisis or self-harm, maintain safety and softly direct them to professional help resources. "
        f"Contextual Stage: The current user session stage is '{stage}'."
    )

    try:
        # Fetch the last 5 messages from the database for contextual short-term memory
        past_messages = ChatMessage.query.order_by(ChatMessage.created_at.desc()).limit(5).all()
        history_context = ""
        for msg in reversed(past_messages):
            history_context += f"{msg.role}: {msg.content}\n"

        # Combine chat history with the new message
        prompt = f"Conversation History:\n{history_context}\nUser says: {user_text}\nGenerate your response."

        # Call the live API request using the lightweight, fast gemini-2.5-flash model
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=ChatResponseSchema,
                temperature=0.7,
            ),
        )

        # Parse the structured JSON returned by Gemini
        result = json.loads(response.text)

    except Exception as e:
        # If it still prints an error, check your terminal console to see exactly why it failed!
        print(f"🚨 Live Gemini API Error Details: {e}")
        result = {
            "text": "I'm right here with you, but I had a little technical hiccup. How are things going?",
            "intent": "fallback",
            "quick_replies": ["I'm okay", "Need to talk"],
            "mood_to_log": "none",
            "show_mood_picker": False
        }

    # Normalize "none" back to Python None for compatibility with your existing db/frontend logic
    mood_value = None if result.get("mood_to_log") == "none" else result.get("mood_to_log")

    # Transition session stages cleanly for compatibility with your existing application logic
    if stage == "greeting":
        set_stage("mood_asked")
    elif stage == "mood_asked" and mood_value:
        set_stage("chatting")
    else:
        set_stage("chatting")

    # Save user message to database
    user_msg = ChatMessage(role="user", content=user_text, intent=result.get("intent", "chat"))
    db.session.add(user_msg)

    # Save bot response to database
    bot_msg = ChatMessage(role="bot", content=result["text"], intent=result.get("intent", "chat"))
    db.session.add(bot_msg)
    db.session.commit()

    return jsonify({
        "text":             result["text"],
        "intent":           result.get("intent", "chat"),
        "quick_replies":    result.get("quick_replies", []),
        "mood_to_log":      mood_value,
        "show_mood_picker": result.get("show_mood_picker", False),
        "bot_message_id":   bot_msg.id,
    })


@chat_bp.route("/mood", methods=["POST"])
def select_mood():
    """
    Handle when user clicks a mood shortcut button. Uses Gemini to dynamically analyze 
    the logged mood and output an empathetic follow-up.
    """
    data     = request.get_json(silent=True) or {}
    mood_key = data.get("mood_key", "").strip()

    if not mood_key:
        return jsonify({"error": "mood_key required"}), 400

    set_stage("chatting")
    client = get_gemini_client()

    class MoodResponseSchema(BaseModel):
        text: str = Field(description="Short response acknowledging their logged mood state.")
        quick_replies: list[str] = Field(description="List of 2 interactive follow-up reply strings.")

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"The user just clicked a mood button indicating they feel: '{mood_key}'. Respond with a short, highly empathetic acknowledging statement and ask an open-ended question.",
            config=types.GenerateContentConfig(
                system_instruction="You are MoodMate. Validate their logged mood quickly and supportively.",
                response_mime_type="application/json",
                response_schema=MoodResponseSchema,
            ),
        )
        result = json.loads(response.text)
    except Exception as e:
        print(f"🚨 Gemini API Error in Mood Route: {e}")
        result = {
            "text": f"Thank you for sharing that you're feeling {mood_key}. Would you like to talk about what's on your mind?",
            "quick_replies": ["Yes, let's talk", "Not right now"]
        }

    bot_msg = ChatMessage(role="bot", content=result["text"], intent="mood_selected")
    db.session.add(bot_msg)
    db.session.commit()

    return jsonify({
        "text":             result["text"],
        "intent":           "mood_selected",
        "quick_replies":    result.get("quick_replies", []),
        "mood_to_log":      mood_key,
        "show_mood_picker": False,
    })


@chat_bp.route("/history", methods=["GET"])
def get_history():
    """Return last 50 messages."""
    messages = ChatMessage.query.order_by(ChatMessage.created_at.asc()).limit(50).all()
    return jsonify([m.to_dict() for m in messages])


@chat_bp.route("/history", methods=["DELETE"])
def clear_history():
    """Delete all chat messages and reset session stage."""
    ChatMessage.query.delete()
    db.session.commit()
    session.pop("chat_stage", None)
    return jsonify({"message": "Chat history cleared"})