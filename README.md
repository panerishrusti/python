# EcoBot — Memory-Based Waste Management Chatbot

EcoBot is a conversational AI assistant that helps users understand different
types of waste, how to dispose of or recycle them correctly, and offers
practical recommendations and suggestions for reducing waste. It runs on a
**llama3.2:latest** model via **Ollama**, with a **Flask** backend and a
**Bootstrap 5** frontend.

The chatbot has **conversation memory** — every message is stored in a local
SQLite database per browser session, and prior turns are replayed to the
model on each new message so it can hold context across the conversation
(e.g. "what about batteries specifically?" after discussing e-waste).

---

## Features

- 💬 Floating chatbot icon (bottom-right) that opens a Bootstrap Offcanvas chat window
- 🧠 Persistent, per-session conversation memory backed by SQLite
- ♻️ Domain knowledge base (`data.json`) covering waste **description, type,
  recycle details, recommendations, and suggestions**
- 🤖 Powered by an LLM (`llama3.2:latest`) through Ollama
- 🎨 Styled entirely with Bootstrap 5 (CDN) — no custom CSS frameworks
- 🔄 "Clear conversation" button to reset chat memory
- ⚡ Quick-prompt buttons for common waste categories (plastic, organic, e-waste, hazardous)

---

## Project Structure

```
session3/
├── app.py                 # Flask backend (routes, SQLite memory, Ollama integration)
├── data.json               # Waste management knowledge base
├── db.sqlite                # SQLite database storing chat history (auto-created)
├── requirements.txt        # Python dependencies (for local install & Render deployment)
├── templates/
│   └── index.html          # Bootstrap-based UI with floating chat widget
└── README.md                # Project documentation (this file)
```

---

## Tech Stack

| Layer          | Technology                          |
|----------------|--------------------------------------|
| Backend        | Python, Flask                        |
| Database       | SQLite (`db.sqlite`)                 |
| LLM            | llama3.2:latest via Ollama           |
| Frontend       | HTML, Bootstrap 5, Bootstrap Icons   |
| Data storage   | JSON knowledge base (`data.json`)    |
| Production server | Gunicorn                          |

---

## Prerequisites

- Python 3.8+
- [Ollama](https://ollama.com) installed (locally, or hosted separately for deployment)
- The `llama3.2:latest` model pulled via Ollama
- pip (Python package manager)

---

## Local Setup & Installation

### 1. Open the project
Open the `session3` folder in your terminal or code editor.

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Pull the LLM model
```bash
ollama pull llama3.2:latest
```

### 4. Start the Ollama server
In a separate terminal window, keep this running:
```bash
ollama serve
```

### 5. Initialize the database (optional — auto-created on first run)
`app.py` automatically creates `db.sqlite` and its `messages` table on
startup if it doesn't already exist. To create it manually instead:
```bash
python -c "
import sqlite3
conn = sqlite3.connect('db.sqlite')
conn.execute('''
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
''')
conn.commit()
conn.close()
print('db.sqlite created')
"
```

### 6. Run the Flask app
```bash
python app.py
```

The server starts at:
```
http://127.0.0.1:5000
```

### 7. Open the app
Visit `http://localhost:5000` in your browser. Click the round chat icon in
the bottom-right corner to open EcoBot and start asking questions.

---

## Usage

Try asking EcoBot things like:

- "Tell me about plastic waste"
- "How do I recycle e-waste?"
- "What should I do with old batteries?"
- "Give me suggestions to reduce food waste"
- "What type of waste is glass?"

Because the chatbot remembers context, you can also follow up naturally:

- "What about the recycling process for that?"
- "And any tips to reduce it?"

Click the **reset icon** (circular arrow) in the chat header to clear the
conversation memory and start fresh.

---

## How Memory Works

1. Each browser session is assigned a unique `session_id` (stored in a Flask
   session cookie).
2. Every user message and bot reply is saved to the `messages` table in
   `db.sqlite`, tagged with that `session_id`.
3. On each new message, the backend retrieves the session's full message
   history and sends it — along with the knowledge base as a system prompt —
   to the Ollama `/api/chat` endpoint.
4. This lets the model refer back to earlier parts of the conversation, just
   like a real assistant.

---

## Knowledge Base (`data.json`)

The chatbot's domain knowledge is structured as a list of waste categories,
each containing:

| Field             | Description                                              |
|-------------------|------------------------------------------------------------|
| `category`         | Name of the waste type (e.g. Plastic Waste)              |
| `description`      | What the waste is                                         |
| `type`              | Biodegradable / non-biodegradable / hazardous / recyclable |
| `recycle_details`  | How the waste is actually processed or recycled           |
| `recommendations`  | Practical disposal do's and don'ts                        |
| `suggestions`       | Ways to reduce, reuse, or replace this type of waste      |

You can extend this file with more categories, and the chatbot will pick up
the new knowledge automatically (no code changes needed).

---

## API Endpoints

| Method | Endpoint    | Description                                  |
|--------|-------------|-----------------------------------------------|
| GET    | `/`          | Renders the main chat webpage                |
| POST   | `/chat`      | Sends a user message, returns the bot's reply |
| GET    | `/history`   | Returns the full chat history for the session |
| POST   | `/reset`     | Clears the conversation memory for the session |

---

## Deploying on Render

Render can host the Flask app itself, but it does **not** run Ollama or GPU
model inference on a standard web service. To deploy, host Ollama as its own
service (a separate Render service with a custom Docker image, or any other
host that runs Ollama), then point this app at it.

### 1. Update the Ollama endpoint
In `app.py`, change:
```python
OLLAMA_URL = "http://localhost:11434/api/chat"
```
to the URL of your hosted Ollama instance, e.g.:
```python
OLLAMA_URL = "https://your-ollama-service.onrender.com/api/chat"
```

### 2. Push the project to a Git repository
Render deploys from GitHub/GitLab, so commit and push `session3/` (or the
repo root containing it) to your remote.

### 3. Create a new Web Service on Render
- **Root Directory:** `session3` (if your repo has other folders)
- **Environment:** Python 3
- **Build Command:**
  ```bash
  pip install -r requirements.txt
  ```
- **Start Command:**
  ```bash
  gunicorn app:app
  ```

### 4. Environment variables
Render sets `PORT` automatically — Gunicorn binds to it without extra
configuration. If your Ollama service requires an API key or auth header,
add it as an environment variable and reference it in `app.py` instead of
hardcoding it.

### 5. Persistent storage note
Render's free/standard web services use an **ephemeral filesystem** — the
`db.sqlite` file will reset on every redeploy or restart. For persistent
chat history in production, use a Render Disk (paid) or migrate to a managed
database (e.g. Render PostgreSQL) instead of SQLite.

---

## Troubleshooting

| Issue                                     | Solution                                                              |
|--------------------------------------------|--------------------------------------------------------------------|
| `ModuleNotFoundError: flask`               | Run `pip install -r requirements.txt` again in the correct Python environment |
| "Could not reach Ollama" error in chat     | Make sure `ollama serve` is running (locally) or `OLLAMA_URL` points to a reachable hosted instance |
| Port 5000 already in use (local)           | Change the port in `app.run(debug=True, port=5000)` at the bottom of `app.py` |
| Model responses are slow                   | Normal for local inference; try a smaller model or check system resources |
| `db.sqlite` appears empty/unreadable as text | It's a binary file — view it with a SQLite extension or the `sqlite3` CLI |
| Chat history disappears after Render redeploy | Expected — Render's filesystem is ephemeral; use a Render Disk or a managed DB for persistence |

---

## Future Improvements

- Add streaming responses for a more real-time typing effect
- Support image uploads for waste identification
- Multi-user authentication with separate persistent histories
- Migrate from SQLite to PostgreSQL for production persistence
- Add a dashboard to visualize recycling stats and popular queries

---

## License

This project is provided for educational purposes. Feel free to modify and
extend it for your own waste management or chatbot projects.
