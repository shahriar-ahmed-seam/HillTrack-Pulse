"""Central application configuration.

All secrets and environment-specific values are read from environment
variables so that nothing sensitive is ever committed to source control.
Copy ``.env.example`` to ``.env`` for local development.
"""
from __future__ import annotations

import os

try:
    # Optional: load a local .env file during development.
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - dotenv is optional in production
    pass


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    """Runtime settings sourced from the environment."""

    APP_NAME: str = os.getenv("APP_NAME", "HillTrack Pulse API")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # CORS — comma separated list of allowed origins. "*" allows all.
    CORS_ORIGINS: list[str] = _split_csv(os.getenv("CORS_ORIGINS", "*"))

    # AI provider selection: "auto" | "ollama" | "gemini" | "none"
    #   auto   -> prefer a reachable local Ollama, fall back to Gemini, then static text
    #   ollama -> use a local/remote Ollama server (default model: gemma3:4b)
    #   gemini -> use Google Gemini (requires GEMINI_API_KEY)
    #   none   -> always use deterministic fallback text (no external calls)
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "auto").lower()

    # Google Gemini
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    # Ollama (local LLM)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "gemma3:4b")

    # Outbreak detection (DBSCAN)
    DBSCAN_EPS: float = float(os.getenv("DBSCAN_EPS", "0.005"))  # ~500m in lat/lng
    DBSCAN_MIN_SAMPLES: int = int(os.getenv("DBSCAN_MIN_SAMPLES", "3"))


settings = Settings()
