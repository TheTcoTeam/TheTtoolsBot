"""Application configuration loaded from environment variables."""

import os


def get_env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


TELEGRAM_BOT_TOKEN: str = get_env("TELEGRAM_BOT_TOKEN")
OWNER_CHAT_ID: int = int(get_env("OWNER_CHAT_ID", "0") or "0")
WEBHOOK_URL: str = get_env("WEBHOOK_URL").rstrip("/")
WEBHOOK_SECRET: str = get_env("WEBHOOK_SECRET", "ttools-default-secret")
PORT: int = int(get_env("PORT", "8000") or "8000")
DB_PATH: str = get_env("DB_PATH", "/tmp/ttools.db" if os.name != "nt" else "ttools.db")
GEMINI_API_KEY: str = get_env("GEMINI_API_KEY")
GROQ_API_KEY: str = get_env("GROQ_API_KEY")
