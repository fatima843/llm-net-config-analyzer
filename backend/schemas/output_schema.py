from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

Severity = Literal["low", "medium", "high", "critical"]
Category = Literal["ip", "routing", "vlan", "acl", "ospf", "reachability", "other"]

class EvidenceItem(BaseModel):
    source: Literal["tool", "config", "parsed", "rag"]
    detail: str

class FixBlock(BaseModel):
    description: str
    config_snippet: str = ""
    verification: List[str] = Field(default_factory=list)

class Issue(BaseModel):
    id: str
    title: str
    severity: Severity
    category: Category
    evidence: List[EvidenceItem] = Field(default_factory=list)
    impact: str
    fix: FixBlock

class AnalysisReport(BaseModel):
    checks_performed: Optional[List[str]] = None
    summary: str
    issues: List[Issue] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
