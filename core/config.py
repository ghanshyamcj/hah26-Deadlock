"""Configuration: API keys and model IDs from Streamlit secrets or environment variables."""
import os


def get_secret(name, default=""):
    try:
        import streamlit as st
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.getenv(name, default)


GEMINI_KEY = get_secret("GEMINI_API_KEY")
GROQ_KEY = get_secret("GROQ_API_KEY")
# Copy the exact current model ID from Google AI Studio / Groq console.
GEMINI_MODEL = get_secret("GEMINI_MODEL", "gemini-3.5-flash")
GROQ_MODEL = get_secret("GROQ_MODEL", "openai/gpt-oss-120b")
GEMINI_VISION_FALLBACK = get_secret("GEMINI_VISION_FALLBACK", "gemini-3.5-flash-lite")
