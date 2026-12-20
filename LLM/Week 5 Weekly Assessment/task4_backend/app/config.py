import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

# Application API key
_app_api_key = os.getenv("APP_API_KEY")

if not _app_api_key:
    raise ValueError("APP_API_KEY is missing from .env file")

API_KEY: str = _app_api_key

# Gemini configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env file")

MODEL: str = "gemini-3.5-flash-lite"
client = genai.Client(api_key=GEMINI_API_KEY)

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:5500",
]

MAX_MESSAGE_LENGTH = 2000
