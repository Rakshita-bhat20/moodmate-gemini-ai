"""
MoodMate — Mood Tracker API Routes
POST /api/mood/log        — Log today's mood
GET  /api/mood/history    — Get all mood logs
GET  /api/mood/stats      — Get mood statistics
GET  /api/mood/streak     — Get current check-in streak
DELETE /api/mood/all      — Clear all mood data
"""

from flask import Blueprint, request, jsonify
from database.db import db, MoodLog
from brain.nlp_engine import get_all_moods
from datetime import date, timedelta

mood_bp = Blueprint("mood", __name__)
MOODS   = get_all_moods()


@mood_bp.route("/log", methods=["POST"])
def log_mood():
    """
    Log or update today's mood.
    Request JSON: { "mood_key": "great" | "good" | "okay" | "low" | "rough" }
    """
    data     = request.get_json(silent=True) or {}
    mood_key = data.get("mood_key", "").strip().lower()

    if mood_key not in MOODS:
        return jsonify({"error": f"Invalid mood. Choose from: {', '.join(MOODS.keys())}"}), 400

    today  = str(date.today())
    score  = MOODS[mood_key]["score"]

    # Upsert — update if today already logged
    existing = MoodLog.query.filter_by(date=today).first()
    if existing:
        existing.mood_key   = mood_key
        existing.mood_score = score
    else:
        entry = MoodLog(date=today, mood_key=mood_key, mood_score=score)
        db.session.add(entry)

    db.session.commit()
    return jsonify({"message": "Mood logged", "date": today, "mood_key": mood_key, "score": score})


@mood_bp.route("/history", methods=["GET"])
def get_history():
    """Return all mood logs sorted by date ascending."""
    logs = MoodLog.query.order_by(MoodLog.date.asc()).all()
    return jsonify([log.to_dict() for log in logs])


@mood_bp.route("/stats", methods=["GET"])
def get_stats():
    """Return aggregate mood statistics."""
    logs = MoodLog.query.all()
    if not logs:
        return jsonify({"total": 0, "average_score": 0, "top_mood": None, "streak": 0})

    total  = len(logs)
    avg    = round(sum(l.mood_score for l in logs) / total, 1)

    # Count per mood
    counts = {}
    for log in logs:
        counts[log.mood_key] = counts.get(log.mood_key, 0) + 1
    top_mood = max(counts, key=counts.get)

    return jsonify({
        "total":         total,
        "average_score": avg,
        "top_mood":      top_mood,
        "top_mood_emoji": MOODS[top_mood]["emoji"],
        "top_mood_label": MOODS[top_mood]["label"],
        "counts":        counts,
        "streak":        _calculate_streak(),
    })


@mood_bp.route("/streak", methods=["GET"])
def get_streak():
    return jsonify({"streak": _calculate_streak()})


@mood_bp.route("/all", methods=["DELETE"])
def clear_all():
    MoodLog.query.delete()
    db.session.commit()
    return jsonify({"message": "All mood logs cleared"})


def _calculate_streak() -> int:
    """Count consecutive days from today backwards that have a mood log."""
    today = date.today()
    streak = 0
    for i in range(365):
        check = today - timedelta(days=i)
        if MoodLog.query.filter_by(date=str(check)).first():
            streak += 1
        else:
            break
    return streak
