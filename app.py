"""
================================================================
 PyStart - Learn Python Programming (Session 3 Project)
================================================================
A beginner-friendly website that teaches Python basics, with an
AI chatbot tutor (powered by the local llama3.2:latest model
through Ollama) that can answer Python questions.

What this app teaches you:
  1. How to build a website with Flask
  2. How to read content from a JSON file        -> data.json
  3. How to store/read data in SQLite             -> db.sqlite
  4. How to build a chatbot popup using only Bootstrap for the UI
  5. How to talk to a local AI model (llama3.2:latest) using Ollama

Before running this app, install the requirements:
    pip install flask requests

You also need Ollama running locally with the llama3.2 model:
    1. Install Ollama            -> https://ollama.com
    2. Pull the model            -> ollama pull llama3.2
    3. Make sure Ollama is running (it listens on http://localhost:11434)

Then run this file:
    python app.py

And open your browser at:
    http://127.0.0.1:5000
================================================================
"""

import json
import os
import sqlite3
from datetime import datetime

import requests
from flask import Flask, render_template, request, jsonify

# ----------------------------------------------------------
# 1. BASIC APP SETUP
# ----------------------------------------------------------
app = Flask(__name__)

# Build absolute paths so the app works no matter where you run it from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
DB_FILE = os.path.join(BASE_DIR, "db.sqlite")

# Local Ollama server settings
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:latest"


# ----------------------------------------------------------
# 2. DATABASE HELPERS (SQLite)
# ----------------------------------------------------------
def init_db():
    """Create the chat_history table the first time the app runs."""
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    connection.commit()
    connection.close()


def save_message(sender, message):
    """Save one chat message ('user' or 'bot') into the database."""
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO chat_history (sender, message, created_at) VALUES (?, ?, ?)",
        (sender, message, datetime.now().isoformat())
    )
    connection.commit()
    connection.close()


def get_chat_history(limit=20):
    """Return the last few chat messages, oldest first."""
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    cursor.execute(
        "SELECT sender, message, created_at FROM chat_history ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    connection.close()
    rows.reverse()  # put back into oldest -> newest order
    return [{"sender": r[0], "message": r[1], "created_at": r[2]} for r in rows]


# ----------------------------------------------------------
# 3. JSON FILE HELPERS (data.json)
# ----------------------------------------------------------
def load_site_data():
    """Read the website's lessons/content and quick-reply buttons from data.json."""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------------
# 4. TALKING TO THE LLAMA3.2 MODEL (through Ollama)
# ----------------------------------------------------------
def ask_llama(user_message, history):
    """
    Send the user's message (plus a bit of recent history) to the
    local llama3.2:latest model running in Ollama, and return its reply.
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are 'PyBot', a patient and encouraging Python programming "
                "tutor on a beginner learning website called PyStart. "
                "Explain concepts in simple terms, use short code examples "
                "when helpful, and keep answers beginner-friendly and concise."
            )
        }
    ]

    # Give the model a little short-term memory of the conversation
    for item in history[-6:]:
        role = "user" if item["sender"] == "user" else "assistant"
        messages.append({"role": role, "content": item["message"]})

    messages.append({"role": "user", "content": user_message})

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"]
    except Exception as e:
        return (
            "Sorry, I could not reach the AI model. "
            "Make sure Ollama is running and llama3.2 is installed. "
            f"(Details: {e})"
        )


# ----------------------------------------------------------
# 5. ROUTES
# ----------------------------------------------------------
@app.route("/")
def home():
    """Show the main learning webpage."""
    site_data = load_site_data()
    return render_template("index.html", site=site_data)


@app.route("/api/chat", methods=["POST"])
def chat():
    """
    Receive a message from the browser's chatbot window,
    ask llama3.2 for a reply, save both messages, and send the reply back.
    """
    body = request.get_json(silent=True) or {}
    user_message = body.get("message", "").strip()

    if not user_message:
        return jsonify({"reply": "Please type something first!"}), 400

    history = get_chat_history()
    save_message("user", user_message)

    bot_reply = ask_llama(user_message, history)
    save_message("bot", bot_reply)

    return jsonify({"reply": bot_reply})


@app.route("/api/history")
def history():
    """Return saved chat history (used to refill the chat window on page load)."""
    return jsonify(get_chat_history())


# ----------------------------------------------------------
# 6. RUN THE APP
# ----------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)