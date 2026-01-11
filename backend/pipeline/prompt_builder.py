from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any

from backend.pipeline.strategies import STRATEGIES

SEVERITY_RUBRIC = """Severity assignment rules (MANDATORY):
- Low: no traffic outage, informational or best-practice
- Medium: limited or partial connectivity impact
- High: major traffic failure for intended communication
- Critical: network-wide outage or serious security exposure

You must assign severity strictly using this rubric.
If uncertain between two levels, choose the lower and explain uncertainty."""

SCHEMA = {
  "summary": "short overall summary",
  "issues": [
    {
      "id": "ISSUE-001",
      "title": "short title",
      "severity": "low|medium|high|critical",
      "category": "ip|routing|vlan|acl|ospf|reachability|other",
      "evidence": [{"source": "tool|config|parsed|rag", "detail": "what you saw"}],
      "impact": "what breaks / risk",
      "fix": {
        "description": "plain language fix",
        "config_snippet": "minimal suggested lines (if applicable)",
        "verification": ["how to verify logically (no live device)"]
      }
    }
  ],
  "assumptions": ["only if necessary"],
  "limitations": ["what you could not conclude"]
}

def build_prompt(
    strategy: str,
    objective: str,
    config_text: str,
    parsed_config: Dict[str, Any],
    tool_report: Dict[str, Any],
    rag_hits: Dict[str, Any] | None = None,
) -> str:
    prompts_dir = Path(__file__).resolve().parents[1] / "prompts"
    template_name = STRATEGIES[strategy]
    template = (prompts_dir / template_name).read_text(encoding="utf-8")

    payload = {
        "objective": objective,
        "config_text": config_text,
        "parsed_config_json": json.dumps(parsed_config, indent=2, ensure_ascii=False),
        "tool_report_json": json.dumps(tool_report, indent=2, ensure_ascii=False),
        "rag_json": json.dumps(rag_hits or {"hits": []}, indent=2, ensure_ascii=False),
        "severity_rubric": SEVERITY_RUBRIC,
        "schema_json": json.dumps(SCHEMA, indent=2, ensure_ascii=False),
    }
    return template.format(**payload)
