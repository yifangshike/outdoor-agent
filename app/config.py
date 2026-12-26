"""Configuration loaded from environment variables.

Day 1 lesson: secrets live in .env, never in code or Git.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # Mock mode works before `pip install -r requirements.txt`
    pass


@dataclass(frozen=True)
class Settings:
    api_key: str = os.getenv("LLM_API_KEY", "")
    base_url: str = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    model: str = os.getenv("LLM_MODEL", "deepseek-flash")
    temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    mock: bool = os.getenv("LLM_MOCK", "1") == "1"


settings = Settings()
