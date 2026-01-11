from __future__ import annotations
import json
from typing import Dict, Any, Optional
import httpx

from backend.config import settings

class LLMError(RuntimeError):
    pass

async def call_llm(prompt: str) -> str:
    provider = settings.LLM_PROVIDER.lower().strip()

    if provider == "mock":
        # Deterministic placeholder output for early wiring/testing
        return json.dumps({
            "summary": "Mock response (set LLM_PROVIDER=ollama for real analysis).",
            "issues": [],
            "assumptions": [],
            "limitations": ["LLM_PROVIDER=mock does not analyze configs."]
        })

    if provider == "ollama":
        url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/generate"
        payload = {
            "model": settings.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": settings.TEMPERATURE,
                "num_predict": settings.MAX_TOKENS,
            }
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(url, json=payload)
            if r.status_code != 200:
                raise LLMError(f"Ollama error {r.status_code}: {r.text}")
            data = r.json()
            return data.get("response", "")

    if provider == "openai":
        # Optional; requires API key. Not needed for an accessible baseline.
        if not settings.OPENAI_API_KEY:
            raise LLMError("OPENAI_API_KEY not set")
        # Implement minimal OpenAI-compatible chat endpoint using httpx
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
        payload = {
            "model": settings.OPENAI_MODEL,
            "temperature": settings.TEMPERATURE,
            "max_tokens": settings.MAX_TOKENS,
            "messages": [
                {"role": "system", "content": "You are a Network Configuration Analyzer. Return ONLY valid JSON."},
                {"role": "user", "content": prompt},
            ]
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(url, headers=headers, json=payload)
            if r.status_code != 200:
                raise LLMError(f"OpenAI error {r.status_code}: {r.text}")
            data = r.json()
            return data["choices"][0]["message"]["content"]

    raise LLMError(f"Unknown LLM_PROVIDER: {settings.LLM_PROVIDER}")
