from __future__ import annotations
from typing import Dict, Any, List
from backend.schemas.parsed_schema import ParsedConfig

def acl_logic_check_basic(parsed: ParsedConfig) -> Dict[str, Any]:
    shadowed: List[Dict[str, Any]] = []
    broad_denies: List[Dict[str, Any]] = []
    implicit_deny_risk: List[Dict[str, Any]] = []

    for acl in parsed.acls:
        seen_deny_any_any = False
        has_permit = False
        for idx, rule in enumerate(acl.rules):
            raw = rule.raw.lower().strip()
            if raw.startswith("permit"):
                has_permit = True
            # extremely simple patterns
            if "deny ip any any" in raw or raw == "deny any any" or raw.endswith("deny ip any any"):
                seen_deny_any_any = True
                broad_denies.append({"acl": acl.name, "line": idx+1, "rule": rule.raw})
                continue
            if seen_deny_any_any and raw.startswith("permit"):
                shadowed.append({"acl": acl.name, "line": idx+1, "rule": rule.raw, "reason": "permit appears after deny ip any any"})
        if has_permit and not any("permit ip any any" in (r.raw.lower()) for r in acl.rules):
            implicit_deny_risk.append({"acl": acl.name, "reason": "ACL has permits but no explicit final permit; implicit deny may block unintended traffic"})

    return {
        "shadowed_rules": shadowed,
        "overly_broad_denies": broad_denies,
        "implicit_deny_risk": implicit_deny_risk,
    }
