"""
MoodMate — Daily Mood & Wellness Chatbot
Flask Backend Entry Point
No external AI API required — uses rule-based NLP engine
"""

from flask import Flask
from config import Config
from database.db import init_db
from routes.chat_routes import chat_bp
from routes.mood_routes import mood_bp
from routes.journal_routes import journal_bp
from routes.tips_routes import tips_bp
from routes.main_routes import main_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize database
    init_db(app)

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(chat_bp,    url_prefix="/api/chat")
    app.register_blueprint(mood_bp,    url_prefix="/api/mood")
    app.register_blueprint(journal_bp, url_prefix="/api/journal")
    app.register_blueprint(tips_bp,    url_prefix="/api/tips")

    return app


if __name__ == "__main__":
    app = create_app()
    print("\n🌿 MoodMate is running at http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)
