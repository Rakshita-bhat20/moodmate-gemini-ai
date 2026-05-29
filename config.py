import os
from dotenv import load_dotenv

# Automatically finds the .env file and loads GEMINI_API_KEY into system memory
load_dotenv()

class Config:
    # Your Flask secret key
    SECRET_KEY = os.environ.get("SECRET_KEY", "moodmate-secret-dev-key")
    
    # Reads the key you pasted in the .env file
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

    # 👇 THIS IS WHAT WAS MISSING 👇
    # This configures Flask to use a local SQLite database file named moodmate.db
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///moodmate.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False