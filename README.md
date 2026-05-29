# 🌿 MoodMate — Full-Stack Daily Wellness Chatbot

A complete Python Flask + SQLite mental wellness chatbot.
**No API keys. No paid services. No internet connection needed.**

---

## 🚀 Quick Start

```bash
# 1. Navigate into the project folder
cd moodmate_full

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
#    Windows:
venv\Scripts\activate
#    Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the app
python app.py
```

Open your browser at **http://127.0.0.1:5000**

---

## 📁 Project Structure

```
moodmate_full/
│
├── app.py                     ← Flask entry point, app factory
├── config.py                  ← All configuration (no secrets needed)
├── requirements.txt           ← Flask + SQLAlchemy only
│
├── brain/
│   ├── __init__.py
│   └── nlp_engine.py          ← Rule-based NLP: intent detection, response library,
│                                  mood detection, wellness tips data
│
├── database/
│   ├── __init__.py
│   ├── db.py                  ← SQLAlchemy models: MoodLog, JournalEntry, ChatMessage
│   └── moodmate.db            ← SQLite file (auto-created on first run)
│
├── routes/
│   ├── __init__.py
│   ├── main_routes.py         ← GET / → serves index.html
│   ├── chat_routes.py         ← /api/chat/* — send, history, clear, mood
│   ├── mood_routes.py         ← /api/mood/* — log, history, stats, streak
│   ├── journal_routes.py      ← /api/journal/* — CRUD entries
│   └── tips_routes.py         ← /api/tips/* — list, filter, detail
│
├── templates/
│   └── index.html             ← Single-page app HTML (Jinja2 template)
│
└── static/
    ├── css/
    │   └── style.css          ← Full dark-theme UI styles
    └── js/
        ├── api.js             ← All fetch() calls to Flask backend
        ├── chat.js            ← Chat UI: messages, typing, mood picker
        ├── tracker.js         ← 35-day heatmap + stats
        ├── tips.js            ← Tips cards + modal
        ├── journal.js         ← Journal CRUD UI
        └── app.js             ← Main controller, navigation, boot
```

---

## 🌐 REST API Reference

### Chat
| Method | Endpoint | Body / Params | Description |
|--------|----------|---------------|-------------|
| POST | `/api/chat/send` | `{ "message": "string" }` | Send user message, get bot response |
| POST | `/api/chat/mood` | `{ "mood_key": "great"\|"good"\|"okay"\|"low"\|"rough" }` | Handle mood button click |
| GET | `/api/chat/history` | — | Last 50 messages |
| DELETE | `/api/chat/history` | — | Clear chat |

### Mood
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/mood/log` | Log today's mood `{ "mood_key": "..." }` |
| GET | `/api/mood/history` | All mood entries |
| GET | `/api/mood/stats` | Avg score, top mood, streak, counts |
| GET | `/api/mood/streak` | Current streak number |
| DELETE | `/api/mood/all` | Clear all mood data |

### Journal
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/journal/entries` | Create entry `{ "content": "..." }` |
| GET | `/api/journal/entries` | All entries (newest first) |
| DELETE | `/api/journal/entries/<id>` | Delete one entry |
| DELETE | `/api/journal/all` | Clear all entries |

### Tips
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tips/` | All tips (optional `?category=breathing`) |
| GET | `/api/tips/<id>` | Single tip with steps |
| GET | `/api/tips/categories` | Available categories |

---

## 🧠 How the Chatbot Works (No AI API!)

The `brain/nlp_engine.py` module uses **rule-based NLP**:

1. **Normalize** — lowercase, strip punctuation
2. **Pattern match** — scan ~80 keywords across 16 intent categories
3. **Score** — count matches per intent; highest wins
4. **Crisis override** — crisis intent always takes priority
5. **Respond** — pick random response from that intent's library
6. **Context** — server session tracks `chat_stage` (greeting → mood_asked → chatting)

**Intent categories:** greeting, crisis, sad, anxious, angry, tired, happy, lonely,
confused, gratitude, breathe, help, sleep, food, work, relationship

---

## 🗄 Database (SQLite)

Three tables, auto-created on first run:

- **`mood_logs`** — date (unique), mood_key, mood_score
- **`journal_entries`** — content, optional mood_key, timestamp
- **`chat_messages`** — role (user/bot), content, detected intent, timestamp

The `moodmate.db` file is created inside the `database/` folder automatically.
To reset everything, just delete `moodmate.db` and restart.

---

## 🛠 Customization

**Add intents** → Add to `INTENT_PATTERNS` and `RESPONSES` in `brain/nlp_engine.py`

**Add wellness tips** → Push to `WELLNESS_TIPS_DATA` list in `brain/nlp_engine.py`

**Change colours** → Edit CSS variables at top of `static/css/style.css`

**Production deploy** → Set `SECRET_KEY` env var, set `DEBUG=False` in `config.py`,
use Gunicorn: `gunicorn -w 4 "app:create_app()"`

---

## ⚠️ Important

MoodMate is a wellness support tool, **not** a substitute for professional mental health care.
Update the crisis helpline numbers in `brain/nlp_engine.py` (`RESPONSES["crisis"]`) for your region.

---

## 📦 Dependencies

```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
```

That's it. No paid APIs, no AI subscriptions, no external services.
