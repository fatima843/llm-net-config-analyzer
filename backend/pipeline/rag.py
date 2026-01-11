from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Tuple
import re

def rag_retrieve_local(query: str, docs_dir: str, k: int = 3) -> Dict[str, Any]:
    """Super-simple keyword-based retrieval (no external deps).
    For your final project, you can replace this with TF-IDF (scikit-learn).
    This version keeps backend runnable with minimal requirements.
    """
    q = query.lower()
    docs_path = Path(docs_dir)
    hits: List[Dict[str, Any]] = []
    if not docs_path.exists():
        return {"hits": []}

    for p in docs_path.glob("*.md"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        score = 0
        for token in set(re.findall(r"[a-zA-Z0-9_]+", q)):
            if token and token in text.lower():
                score += 1
        if score > 0:
            # Return a short snippet
            idx = text.lower().find(q.split()[0]) if q.split() else 0
            snippet = text[max(0, idx-200): idx+300].strip()
            hits.append({"doc_id": p.name, "chunk_id": "auto", "text": snippet, "score": float(score)})

    hits.sort(key=lambda x: x["score"], reverse=True)
    return {"hits": hits[:k]}
