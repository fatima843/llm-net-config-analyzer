from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Interface(BaseModel):
    name: str
    ip: Optional[str] = None  # "10.0.0.1/24"
    admin_state: Optional[str] = None  # "up"|"down"|None
    switchport_mode: Optional[str] = None  # "access"|"trunk"|None
    access_vlan: Optional[int] = None
    trunk_allowed_vlans: Optional[str] = None  # raw string e.g. "10,20"

class Vlan(BaseModel):
    vlan_id: int
    name: Optional[str] = None

class StaticRoute(BaseModel):
    destination: str  # network or host
    mask: Optional[str] = None  # dotted mask
    prefix: Optional[int] = None  # CIDR if computed
    next_hop: Optional[str] = None
    out_interface: Optional[str] = None

class ACLRule(BaseModel):
    raw: str
    action: Optional[str] = None  # permit/deny
    proto: Optional[str] = None
    src: Optional[str] = None
    dst: Optional[str] = None

class ACL(BaseModel):
    name: str
    rules: List[ACLRule] = Field(default_factory=list)

class OSPFNetStmt(BaseModel):
    network: str
    wildcard: str
    area: str

class OSPF(BaseModel):
    process_id: str
    network_statements: List[OSPFNetStmt] = Field(default_factory=list)

class ParsedConfig(BaseModel):
    interfaces: List[Interface] = Field(default_factory=list)
    vlans: List[Vlan] = Field(default_factory=list)
    svis: List[Interface] = Field(default_factory=list)  # SVI as interface entries
    static_routes: List[StaticRoute] = Field(default_factory=list)
    acls: List[ACL] = Field(default_factory=list)
    ospf: List[OSPF] = Field(default_factory=list)
    raw_extras: Dict[str, Any] = Field(default_factory=dict)
