from __future__ import annotations
import re

_SECRET_PATTERNS = [
    (re.compile(r'(?i)(password\s+)(\S+)'), r'\1<REDACTED>'),
    (re.compile(r'(?i)(secret\s+)(\S+)'), r'\1<REDACTED>'),
    (re.compile(r'(?i)(key\s+)(\S+)'), r'\1<REDACTED>'),
]

def preprocess_config(config_text: str) -> str:
    text = config_text.replace('\r\n', '\n')
    # Trim trailing spaces
    text = '\n'.join([line.rstrip() for line in text.split('\n')])
    # Redact secrets
    for pat, repl in _SECRET_PATTERNS:
        text = pat.sub(repl, text)
    return text.strip() + "\n"
