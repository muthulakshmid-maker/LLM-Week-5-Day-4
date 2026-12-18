import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite",
)

USER1_API_KEY = os.getenv("USER1_API_KEY")
USER2_API_KEY = os.getenv("USER2_API_KEY")
