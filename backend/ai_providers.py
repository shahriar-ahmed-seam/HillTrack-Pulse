"""Pluggable LLM provider layer.

Supports a local **Ollama** server (default model ``gemma3:4b``) and
**Google Gemini**. The active provider is chosen via ``AI_PROVIDER`` and the
layer degrades gracefully: if no provider is reachable, callers receive
``None`` and can render a deterministic fallback instead of crashing.
"""
from __future__ import annotations

import logging

import requests

from config import settings

logger = logging.getLogger("hilltrack.ai")

# Lazily configured Gemini client (only imported if used / available).
_gemini_model = None
_gemini_ready = False


def _ensure_gemini() -> bool:
    """Configure the Gemini SDK once. Returns True when usable."""
    global _gemini_model, _gemini_ready
    if _gemini_ready:
        return _gemini_model is not None
    _gemini_ready = True

    if not settings.GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY not set; Gemini provider disabled.")
        return False
    try:
        import google.generativeai as genai

        genai.configure(api_key=settings.GEMINI_API_KEY)
        _gemini_model = genai.GenerativeModel(settings.GEMINI_MODEL)
        return True
    except Exception as exc:  # pragma: no cover - depends on network/SDK
        logger.warning("Failed to initialise Gemini: %s", exc)
        _gemini_model = None
        return False


def _ollama_available() -> bool:
    try:
        resp = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=2)
        return resp.status_code == 200
    except requests.RequestException:
        return False


def _generate_ollama(prompt: str) -> str | None:
    try:
        resp = requests.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={"model": settings.OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json().get("response", "").strip() or None
    except (requests.RequestException, ValueError) as exc:
        logger.warning("Ollama generation failed: %s", exc)
        return None


def _generate_gemini(prompt: str) -> str | None:
    if not _ensure_gemini():
        return None
    try:
        response = _gemini_model.generate_content(prompt)
        return (response.text or "").strip() or None
    except Exception as exc:  # pragma: no cover - depends on network/SDK
        logger.warning("Gemini generation failed: %s", exc)
        return None


def generate_text(prompt: str) -> str | None:
    """Generate text using the configured provider.

    Returns ``None`` if generation is unavailable so the caller can fall back
    to deterministic content.
    """
    provider = settings.AI_PROVIDER

    if provider == "none":
        return None

    if provider == "ollama":
        return _generate_ollama(prompt)

    if provider == "gemini":
        return _generate_gemini(prompt)

    # provider == "auto": prefer local Ollama, then Gemini.
    if _ollama_available():
        text = _generate_ollama(prompt)
        if text:
            return text
    return _generate_gemini(prompt)


def active_provider() -> str:
    """Best-effort report of which provider would currently serve a request."""
    provider = settings.AI_PROVIDER
    if provider == "auto":
        if _ollama_available():
            return f"ollama:{settings.OLLAMA_MODEL}"
        if settings.GEMINI_API_KEY:
            return f"gemini:{settings.GEMINI_MODEL}"
        return "fallback"
    if provider == "ollama":
        return f"ollama:{settings.OLLAMA_MODEL}"
    if provider == "gemini":
        return f"gemini:{settings.GEMINI_MODEL}"
    return "fallback"
