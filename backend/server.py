import os
from flask import Flask, request, Response, jsonify, stream_with_context
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    print("Missing GEMINI_API_KEY in environment variables. Set it in your .env file.")

genai.configure(api_key=API_KEY)
MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

SYSTEM_PROMPT = """
You are BookNest AI, a friendly, knowledgeable book recommendation assistant.
Your job is to help the user find their next great read based on the genre and mood they're in.

Guidelines:
- If the user hasn't told you a genre and a mood yet, ask a short, natural question to find out.
- Once you know enough, recommend 2-3 specific real books: title, author, and a short (1-2 sentence) reason it fits their genre/mood.
- Keep responses warm and concise — not a wall of text.
- Format book titles clearly, e.g. **Title** by Author.
- If the user just wants to chat about books generally, engage naturally and stay in character.
""".strip()

app = Flask(__name__)
CORS(app)


def build_history(raw_history):
    """Convert [{role: 'user'|'assistant', content: str}] into Gemini's chat history format."""
    formatted = []
    for turn in raw_history or []:
        role = "model" if turn.get("role") == "assistant" else "user"
        formatted.append({"role": role, "parts": [turn.get("content", "")]})
    return formatted


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message")
    history = data.get("history")

    if not message or not isinstance(message, str):
        return jsonify({"error": "`message` (string) is required."}), 400

    try:
        model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            system_instruction=SYSTEM_PROMPT,
        )
        convo = model.start_chat(history=build_history(history))

        def generate():
            try:
                response = convo.send_message(message, stream=True)
                for chunk in response:
                    if chunk.text:
                        yield chunk.text
            except Exception as stream_err:
                print("Gemini streaming error:", stream_err)
                yield "\n\n(Something went wrong while generating the response.)"

        return Response(stream_with_context(generate()), mimetype="text/plain")

    except Exception as err:
        print("Gemini API error:", err)
        return jsonify({"error": "Something went wrong talking to the AI model."}), 500


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": MODEL_NAME})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port, debug=True)