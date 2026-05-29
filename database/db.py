"""
MoodMate — Database Models & Initialization
Uses SQLite via SQLAlchemy. No external DB server needed.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()


class MoodLog(db.Model):
    """Daily mood check-in entries."""
    __tablename__ = "mood_logs"

    id         = db.Column(db.Integer, primary_key=True)
    date       = db.Column(db.String(10), nullable=False, unique=True)   # YYYY-MM-DD
    mood_key   = db.Column(db.String(20), nullable=False)                # great/good/okay/low/rough
    mood_score = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":        self.id,
            "date":      self.date,
            "mood_key":  self.mood_key,
            "mood_score": self.mood_score,
        }


class JournalEntry(db.Model):
    """Private journal entries."""
    __tablename__ = "journal_entries"

    id         = db.Column(db.Integer, primary_key=True)
    content    = db.Column(db.Text, nullable=False)
    mood_key   = db.Column(db.String(20), nullable=True)   # optional mood tag
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":         self.id,
            "content":    self.content,
            "mood_key":   self.mood_key,
            "created_at": self.created_at.strftime("%d %b %Y, %I:%M %p"),
        }


class ChatMessage(db.Model):
    """Persisted chat history."""
    __tablename__ = "chat_messages"

    id         = db.Column(db.Integer, primary_key=True)
    role       = db.Column(db.String(10), nullable=False)  # user | bot
    content    = db.Column(db.Text, nullable=False)
    intent     = db.Column(db.String(30), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":      self.id,
            "role":    self.role,
            "content": self.content,
            "time":    self.created_at.strftime("%I:%M %p"),
        }


def init_db(app):
    """Initialize database with app context."""
    db.init_app(app)
    with app.app_context():
        db.create_all()
        print("✅  Database ready — moodmate.db")
