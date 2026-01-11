from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal, Any, Dict

from backend.config import settings
from backend.pipeline.orchestrator import analyze_config
from backend.pipeline.strategies import STRATEGIES

app = FastAPI(title="LLM Network Configuration Analyzer", version="0.1.0")

# Enable CORS for a simple static HTML frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

StrategyName = Literal[
    "zero_shot",
    "few_shot",
    "structured_reasoning",
    "self_critique",
    "tool_agent",
]

class AnalyzeRequest(BaseModel):
    strategy: StrategyName = Field(default=settings.DEFAULT_STRATEGY)  # type: ignore
    objective: str = Field(default="")
    config_text: str = Field(min_length=1, description="Raw device configuration text")
    rag: bool = Field(default=True, description="Enable local RAG retrieval for explanations")

class AnalyzeResponse(BaseModel):
    result: Dict[str, Any]
    meta: Dict[str, Any]

@app.get("/strategies")
def list_strategies():
    return {"strategies": list(STRATEGIES.keys())}

@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    if req.strategy not in STRATEGIES:
        raise HTTPException(status_code=400, detail=f"Unknown strategy: {req.strategy}")

    result, meta = await analyze_config(
        config_text=req.config_text,
        objective=req.objective,
        strategy=req.strategy,
        rag=req.rag,
    )
    return AnalyzeResponse(result=result, meta=meta)

@app.get("/health")
def health():
    return {"status": "ok", "llm_provider": settings.LLM_PROVIDER}
