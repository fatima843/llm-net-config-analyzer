from __future__ import annotations
from typing import Tuple, Dict, Any
import time
from pathlib import Path

from backend.pipeline.preprocess import preprocess_config
from backend.pipeline.parse_config import config_parse_basic
from backend.pipeline.tool_runner import run_tools
from backend.pipeline.prompt_builder import build_prompt
from backend.pipeline.llm_client import call_llm
from backend.pipeline.validate_output import validate_or_repair
from backend.pipeline.rag import rag_retrieve_local

async def analyze_config(
    config_text: str,
    objective: str,
    strategy: str,
    rag: bool = True,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    t0 = time.time()

    clean = preprocess_config(config_text)
    parsed = config_parse_basic(clean)
    tool_report = run_tools(parsed, objective=objective)

    rag_hits = None
    if rag:
        # docs directory is at repo root: ../docs (relative to backend/)
        repo_root = Path(__file__).resolve().parents[2]
        docs_dir = str(repo_root / "docs")
        rag_hits = rag_retrieve_local(
            query=f"{objective}\nKey topics: IP subnet overlap, static routes, ACL ordering, VLAN trunk, OSPF",
            docs_dir=docs_dir,
            k=3,
        )

    prompt = build_prompt(
        strategy=strategy,
        objective=objective,
        config_text=clean,
        parsed_config=parsed.model_dump(),
        tool_report=tool_report,
        rag_hits=rag_hits,
    )

    llm_text = await call_llm(prompt)
    report, val_meta = validate_or_repair(llm_text)

    meta = {
        "strategy": strategy,
        "rag_enabled": rag,
        "timing_ms": int((time.time() - t0) * 1000),
        "validation": val_meta,
        "tool_summary": {
            "invalid_ips": len(tool_report["ip_subnet_validate"]["invalid_ip_entries"]),
            "overlaps": len(tool_report["subnet_overlap_check"]["overlaps"]),
            "routes_next_hop_issues": len(tool_report["static_route_sanity_check"]["next_hop_not_on_connected_subnet"]),
            "acl_shadowed": len(tool_report["acl_logic_check_basic"]["shadowed_rules"]),
        },
    }
    return report, meta
