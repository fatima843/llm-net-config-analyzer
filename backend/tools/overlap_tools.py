from __future__ import annotations
from ipaddress import ip_network
from typing import List, Dict, Any

def subnet_overlap_check(subnets: List[str]) -> Dict[str, Any]:
    nets = []
    for s in subnets:
        try:
            nets.append(ip_network(s, strict=False))
        except Exception:
            continue

    overlaps: List[Dict[str, str]] = []
    for i in range(len(nets)):
        for j in range(i+1, len(nets)):
            a, b = nets[i], nets[j]
            if a.overlaps(b) and a != b:
                overlaps.append({"subnet_a": str(a), "subnet_b": str(b)})
    return {"overlaps": overlaps}
