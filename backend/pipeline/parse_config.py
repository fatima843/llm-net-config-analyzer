from __future__ import annotations
import re
from typing import List, Dict, Any, Optional
from backend.schemas.parsed_schema import ParsedConfig, Interface, Vlan, StaticRoute, ACL, ACLRule, OSPF, OSPFNetStmt

IFACE_RE = re.compile(r'(?im)^interface\s+(?P<name>\S+)(?P<body>(?:\n\s+.*)*)', re.MULTILINE)
IPADDR_RE = re.compile(r'(?im)^\s*ip address\s+(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mask>\d+\.\d+\.\d+\.\d+)')
SHUT_RE = re.compile(r'(?im)^\s*shutdown\s*$')
NOSHUT_RE = re.compile(r'(?im)^\s*no shutdown\s*$')
SW_MODE_RE = re.compile(r'(?im)^\s*switchport mode\s+(access|trunk)\s*$')
ACC_VLAN_RE = re.compile(r'(?im)^\s*switchport access vlan\s+(\d+)\s*$')
TRUNK_ALLOW_RE = re.compile(r'(?im)^\s*switchport trunk allowed vlan\s+(.+)$')

VLAN_RE = re.compile(r'(?im)^vlan\s+(\d+)(?:\n\s+name\s+(.+))?', re.MULTILINE)

IP_ROUTE_RE = re.compile(r'(?im)^ip route\s+(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\S+)(?:\s+(\S+))?')

# Very basic ACL extraction
ACL_NAMED_RE = re.compile(r'(?im)^ip access-list\s+(standard|extended)\s+(?P<name>\S+)(?P<body>(?:\n\s+.*)*)', re.MULTILINE)
ACL_RULE_RE = re.compile(r'(?im)^\s*(permit|deny)\s+.*$')

OSPF_RE = re.compile(r'(?im)^router ospf\s+(?P<pid>\S+)(?P<body>(?:\n\s+.*)*)', re.MULTILINE)
OSPF_NET_RE = re.compile(r'(?im)^\s*network\s+(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+area\s+(\S+)\s*$')

def _mask_to_prefix(mask: str) -> Optional[int]:
    try:
        import ipaddress
        return ipaddress.ip_network(f"0.0.0.0/{mask}").prefixlen
    except Exception:
        return None

def config_parse_basic(config_text: str) -> ParsedConfig:
    interfaces: List[Interface] = []
    svis: List[Interface] = []
    vlans: List[Vlan] = []
    routes: List[StaticRoute] = []
    acls: List[ACL] = []
    ospf_list: List[OSPF] = []

    # VLANs
    for m in VLAN_RE.finditer(config_text):
        vid = int(m.group(1))
        name = (m.group(2) or "").strip() or None
        vlans.append(Vlan(vlan_id=vid, name=name))

    # Interfaces
    for m in IFACE_RE.finditer(config_text):
        name = m.group("name")
        body = m.group("body") or ""
        admin_state = None
        if SHUT_RE.search(body):
            admin_state = "down"
        elif NOSHUT_RE.search(body):
            admin_state = "up"

        ip = None
        ipm = IPADDR_RE.search(body)
        if ipm:
            prefix = _mask_to_prefix(ipm.group("mask"))
            if prefix is not None:
                ip = f"{ipm.group('ip')}/{prefix}"
            else:
                ip = f"{ipm.group('ip')}/{ipm.group('mask')}"

        sp_mode = None
        spm = SW_MODE_RE.search(body)
        if spm:
            sp_mode = spm.group(1).lower()

        access_vlan = None
        av = ACC_VLAN_RE.search(body)
        if av:
            access_vlan = int(av.group(1))

        trunk_allowed = None
        ta = TRUNK_ALLOW_RE.search(body)
        if ta:
            trunk_allowed = ta.group(1).strip()

        iface = Interface(
            name=name,
            ip=ip,
            admin_state=admin_state,
            switchport_mode=sp_mode,
            access_vlan=access_vlan,
            trunk_allowed_vlans=trunk_allowed,
        )

        if name.lower().startswith("vlan"):
            svis.append(iface)
        else:
            interfaces.append(iface)

    # Static routes
    for m in IP_ROUTE_RE.finditer(config_text):
        dest, mask, nh, extra = m.group(1), m.group(2), m.group(3), m.group(4)
        prefix = _mask_to_prefix(mask)
        out_if = None
        next_hop = None
        # Cisco syntax: ip route DEST MASK {NEXT_HOP | OUT_IF} [NEXT_HOP]
        if re.match(r'^\d+\.\d+\.\d+\.\d+$', nh):
            next_hop = nh
        else:
            out_if = nh
            if extra and re.match(r'^\d+\.\d+\.\d+\.\d+$', extra):
                next_hop = extra
        routes.append(StaticRoute(destination=dest, mask=mask, prefix=prefix, next_hop=next_hop, out_interface=out_if))

    # Named ACLs
    for m in ACL_NAMED_RE.finditer(config_text):
        name = m.group("name")
        body = m.group("body") or ""
        rules: List[ACLRule] = []
        for line in body.splitlines():
            line = line.strip()
            if not line:
                continue
            if ACL_RULE_RE.match(line):
                rules.append(ACLRule(raw=line))
        acls.append(ACL(name=name, rules=rules))

    # OSPF
    for m in OSPF_RE.finditer(config_text):
        pid = m.group("pid")
        body = m.group("body") or ""
        nets: List[OSPFNetStmt] = []
        for nm in OSPF_NET_RE.finditer(body):
            nets.append(OSPFNetStmt(network=nm.group(1), wildcard=nm.group(2), area=nm.group(3)))
        ospf_list.append(OSPF(process_id=pid, network_statements=nets))

    return ParsedConfig(
        interfaces=interfaces,
        svis=svis,
        vlans=vlans,
        static_routes=routes,
        acls=acls,
        ospf=ospf_list,
        raw_extras={},
    )
