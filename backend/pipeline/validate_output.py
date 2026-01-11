from __future__ import annotations
import json
import re
from typing import Any, Dict, Tuple, Optional

from pydantic import ValidationError
from backend.schemas.output_schema import AnalysisReport

_JSON_RE = re.compile(r'\{.*\}', re.DOTALL)

def _extract_json(text: str) -> Optional[str]:
    m = _JSON_RE.search(text.strip())
    if m:
        return m.group(0)
    return None

def validate_or_repair(llm_text: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Returns (report_dict, meta). Tries to parse and validate.
    If parsing fails, extracts first JSON object. If still fails, returns minimal error report.
    """
    meta: Dict[str, Any] = {"valid": False, "repair_used": False, "errors": []}
    raw = llm_text.strip()

    candidate = raw
    try:
        data = json.loads(candidate)
        report = AnalysisReport.model_validate(data).model_dump()
        meta["valid"] = True
        return report, meta
    except Exception as e:
        meta["errors"].append(f"initial_parse_or_validate_failed: {type(e).__name__}: {e}")

    extracted = _extract_json(raw)
    if extracted:
        try:
            data = json.loads(extracted)
            report = AnalysisReport.model_validate(data).model_dump()
            meta["valid"] = True
            meta["repair_used"] = True
            return report, meta
        except Exception as e:
            meta["errors"].append(f"extracted_json_parse_failed: {type(e).__name__}: {e}")

    # Last resort: minimal structured failure
    fail_report = {
        "summary": "LLM output was not valid JSON matching the schema.",
        "issues": [],
        "assumptions": [],
        "limitations": ["Output validation failed; see meta.errors."]
    }
    return fail_report, meta
