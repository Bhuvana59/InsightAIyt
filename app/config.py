import os
from dotenv import load_dotenv

# Load variables from .env into the environment
load_dotenv()

class Config:
    """
    Centralized configuration class.
    All environment-dependent values are read here ONCE,
    so the rest of the app just imports `Config` instead of
    calling os.getenv() everywhere.
    """
    MONGO_URI = os.getenv("MONGO_URI")
    DB_NAME = os.getenv("DB_NAME")
    YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
    DEBUG = os.getenv("FLASK_ENV") == "development"
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")