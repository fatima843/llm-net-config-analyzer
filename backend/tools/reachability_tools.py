from __future__ import annotations
from ipaddress import ip_interface, ip_network
from typing import Dict, Any, List, Tuple, Optional
from backend.schemas.parsed_schema import ParsedConfig

def reachability_graph_check(parsed: ParsedConfig, objective: str = "") -> Dict[str, Any]:
    """Very lightweight reachability:
    - Treat each SVI (VlanX) as a routable segment node.
    - If at least two SVIs exist and 'ip routing' is assumed, then VLANs can reach each other unless an ACL tool flags broad deny.
    This is intentionally conservative and explainable.
    """

    vlan_nodes: List[str] = []
    vlan_subnets: Dict[str, str] = {}
    for svi in parsed.svis:
        name = svi.name
        if not name.lower().startswith("vlan"):
            continue
        vlan_nodes.append(name)
        if svi.ip:
            try:
                vlan_subnets[name] = str(ip_interface(svi.ip).network)
            except Exception:
                pass

    reach: List[Dict[str, str]] = []
    for src in vlan_nodes:
        for dst in vlan_nodes:
            if src == dst:
                continue
            # default to reachable if both have IPs
            if src in vlan_subnets and dst in vlan_subnets:
                reach.append({"src": src, "dst": dst, "status": "unknown", "reason_chain": "Not fully simulated; use static route + ACL tools for evidence"})
            else:
                reach.append({"src": src, "dst": dst, "status": "no", "reason_chain": "Missing SVI IP on one side"})

    missing_gateway: List[Dict[str, str]] = []
    if objective and "vlan" in objective.lower() and len(vlan_nodes) == 0:
        missing_gateway.append({"reason": "Objective mentions VLAN reachability but no SVIs were found"})

    return {
        "vlan_nodes": vlan_nodes,
        "vlan_subnets": vlan_subnets,
        "reachability": reach,
        "missing_gateway": missing_gateway,
    }
