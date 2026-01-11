from __future__ import annotations
from ipaddress import ip_network, ip_address, ip_interface
from typing import Dict, Any, List, Optional
from backend.schemas.parsed_schema import ParsedConfig

def _connected_networks(parsed: ParsedConfig) -> List[str]:
    nets: List[str] = []
    for i in list(parsed.interfaces) + list(parsed.svis):
        if not i.ip:
            continue
        try:
            iface = ip_interface(i.ip)
            nets.append(str(iface.network))
        except Exception:
            continue
    return nets

def static_route_sanity_check(parsed: ParsedConfig) -> Dict[str, Any]:
    connected = []
    for s in _connected_networks(parsed):
        try:
            connected.append(ip_network(s, strict=False))
        except Exception:
            pass

    next_hop_not_on_connected_subnet: List[Dict[str, Any]] = []
    redundant_routes: List[Dict[str, Any]] = []

    for r in parsed.static_routes:
        # destination network
        dest_net = None
        if r.prefix is not None:
            try:
                dest_net = ip_network(f"{r.destination}/{r.prefix}", strict=False)
            except Exception:
                dest_net = None
        elif r.mask:
            try:
                dest_net = ip_network(f"{r.destination}/{r.mask}", strict=False)
            except Exception:
                dest_net = None

        if dest_net:
            for cn in connected:
                if dest_net == cn:
                    redundant_routes.append({"route": r.model_dump(), "reason": "destination is directly connected"})
                    break

        if r.next_hop:
            try:
                nh = ip_address(r.next_hop)
                if not any(nh in cn for cn in connected):
                    next_hop_not_on_connected_subnet.append({"route": r.model_dump(), "next_hop": r.next_hop})
            except Exception:
                next_hop_not_on_connected_subnet.append({"route": r.model_dump(), "next_hop": r.next_hop, "reason": "invalid next-hop ip"})

    return {
        "next_hop_not_on_connected_subnet": next_hop_not_on_connected_subnet,
        "redundant_routes": redundant_routes,
    }
