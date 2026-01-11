from __future__ import annotations
from ipaddress import ip_interface, ip_network
from typing import Dict, Any, List, Tuple, Optional
from backend.schemas.parsed_schema import ParsedConfig

def ip_subnet_validate(parsed: ParsedConfig) -> Dict[str, Any]:
    invalid: List[Dict[str, str]] = []
    normalized_ifaces: List[Dict[str, str]] = []
    subnets: List[str] = []
    ip_to_iface: Dict[str, List[str]] = {}

    def handle_iface(name: str, ip_cidr: Optional[str], kind: str):
        if not ip_cidr:
            return
        try:
            iface = ip_interface(ip_cidr)
            normalized = str(iface)
            normalized_ifaces.append({"name": name, "ip": normalized, "kind": kind})
            net = iface.network
            subnets.append(str(net))
            ip_to_iface.setdefault(str(iface.ip), []).append(name)
        except Exception:
            invalid.append({"interface": name, "ip": ip_cidr, "kind": kind})

    for i in parsed.interfaces:
        handle_iface(i.name, i.ip, "interface")
    for s in parsed.svis:
        handle_iface(s.name, s.ip, "svi")

    duplicate_ips = [{"ip": ip, "interfaces": names} for ip, names in ip_to_iface.items() if len(names) > 1]

    return {
        "invalid_ip_entries": invalid,
        "normalized_interfaces": normalized_ifaces,
        "subnets": sorted(list(set(subnets))),
        "duplicate_ips": duplicate_ips,
    }
