import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()


class Config:
    APP_NAME = "AI-Solution"
    APP_TAGLINE = "Industrial AI Automation"
    SECRET_KEY = os.getenv("SECRET_KEY", "ai-solution-super-secret-key-2024-xK9mP2nQ")
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ai_solution.db")

    # OpenRouter API Integration (ALINSIGHT Chatbot)
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-v4-flash:free")
    OPENROUTER_URL = os.getenv("OPENROUTER_URL", "https://openrouter.ai/api/v1/chat/completions")


config = Config()
