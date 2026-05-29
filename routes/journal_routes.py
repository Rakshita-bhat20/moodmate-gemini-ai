"""
MoodMate — Journal API Routes
POST   /api/journal/entries       — Create a new journal entry
GET    /api/journal/entries       — Get all journal entries (newest first)
DELETE /api/journal/entries/<id>  — Delete a specific entry
DELETE /api/journal/all           — Clear all journal entries
"""

from flask import Blueprint, request, jsonify
from database.db import db, JournalEntry

journal_bp = Blueprint("journal", __name__)


@journal_bp.route("/entries", methods=["POST"])
def create_entry():
    """
    Create a new journal entry.
    Request JSON: { "content": "text", "mood_key": "optional" }
    """
    data    = request.get_json(silent=True) or {}
    content = (data.get("content") or "").strip()
    mood    = data.get("mood_key", "").strip() or None

    if not content:
        return jsonify({"error": "Content cannot be empty"}), 400

    entry = JournalEntry(content=content, mood_key=mood)
    db.session.add(entry)
    db.session.commit()

    return jsonify({"message": "Entry saved", "entry": entry.to_dict()}), 201


@journal_bp.route("/entries", methods=["GET"])
def get_entries():
    """Return all entries, newest first."""
    entries = JournalEntry.query.order_by(JournalEntry.created_at.desc()).all()
    return jsonify([e.to_dict() for e in entries])


@journal_bp.route("/entries/<int:entry_id>", methods=["DELETE"])
def delete_entry(entry_id):
    """Delete a specific journal entry."""
    entry = JournalEntry.query.get_or_404(entry_id)
    db.session.delete(entry)
    db.session.commit()
    return jsonify({"message": f"Entry {entry_id} deleted"})


@journal_bp.route("/all", methods=["DELETE"])
def clear_all():
    """Delete all journal entries."""
    JournalEntry.query.delete()
    db.session.commit()
    return jsonify({"message": "All journal entries cleared"})
