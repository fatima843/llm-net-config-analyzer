from __future__ import annotations
from pydantic import BaseModel
import os

class Settings(BaseModel):
    # LLM provider: "ollama" (default), "openai" (optional), or "mock"
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")

    # Ollama settings (free, local)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")  # choose any installed model

    # OpenAI optional (not required)
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # LLM generation parameters
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.2"))
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "1400"))

    # Prompt strategy
    DEFAULT_STRATEGY: str = os.getenv("DEFAULT_STRATEGY", "self_critique")

settings = Settings()
