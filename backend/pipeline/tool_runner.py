from __future__ import annotations
from typing import Dict, Any
from backend.schemas.parsed_schema import ParsedConfig
from backend.tools.ip_tools import ip_subnet_validate
from backend.tools.overlap_tools import subnet_overlap_check
from backend.tools.route_tools import static_route_sanity_check
from backend.tools.acl_tools import acl_logic_check_basic
from backend.tools.reachability_tools import reachability_graph_check

def run_tools(parsed: ParsedConfig, objective: str = "") -> Dict[str, Any]:
    ip_report = ip_subnet_validate(parsed)
    overlap_report = subnet_overlap_check(ip_report.get("subnets", []))
    route_report = static_route_sanity_check(parsed)
    acl_report = acl_logic_check_basic(parsed)
    reach_report = reachability_graph_check(parsed, objective=objective)

    return {
        "ip_subnet_validate": ip_report,
        "subnet_overlap_check": overlap_report,
        "static_route_sanity_check": route_report,
        "acl_logic_check_basic": acl_report,
        "reachability_graph_check": reach_report,
    }
