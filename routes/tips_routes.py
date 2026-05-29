"""
MoodMate — Wellness Tips API Routes
GET /api/tips/            — Get all tips (optional ?category=breathing)
GET /api/tips/<id>        — Get a specific tip with full steps
GET /api/tips/categories  — Get list of available categories
"""

from flask import Blueprint, request, jsonify
from brain.nlp_engine import get_all_wellness_tips

tips_bp = Blueprint("tips", __name__)


@tips_bp.route("/", methods=["GET"])
def get_tips():
    """Return wellness tips, optionally filtered by category."""
    category = request.args.get("category", "").strip().lower()
    tips = get_all_wellness_tips()
    if category and category != "all":
        tips = [t for t in tips if t["category"] == category]
    return jsonify(tips)


@tips_bp.route("/<int:tip_id>", methods=["GET"])
def get_tip(tip_id):
    """Return a single tip by ID with full steps."""
    tips = get_all_wellness_tips()
    tip  = next((t for t in tips if t["id"] == tip_id), None)
    if not tip:
        return jsonify({"error": "Tip not found"}), 404
    return jsonify(tip)


@tips_bp.route("/categories", methods=["GET"])
def get_categories():
    """Return unique category list."""
    tips = get_all_wellness_tips()
    cats = sorted(set(t["category"] for t in tips))
    return jsonify(cats)
