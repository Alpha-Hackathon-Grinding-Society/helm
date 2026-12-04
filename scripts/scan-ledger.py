#!/usr/bin/env python3
"""Scan ledger snapshots for secrets and raw prompts before they are committed. Read-only.

Every value is read with its JSON field path, because the ledgers are full of 64-hex
transaction hashes that look exactly like private keys: a 64-hex value is flagged only under
a field that is not a hash, topic, block or id. Also flagged: known token formats (Anthropic,
OpenAI, GitHub, AWS, Slack, JWT, Bearer, PEM), credentials or keys in URLs, provider RPC keys,
key=value secrets, and prompt-like fields. Exits 1 on any finding.

    python3 scripts/scan-ledger.py FILE.jsonl [...]
"""
import json, re, sys
from collections import Counter
HEX64 = re.compile(r"^(0x)?[0-9a-fA-F]{64}$")
HASHY = re.compile(r"(hash|tx|topic|block|digest|sha|root|id)$", re.I)
TOKENS = {
    "anthropic": re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}"), "openai": re.compile(r"\bsk-[A-Za-z0-9]{20,}"),
    "github": re.compile(r"\b(ghp|gho|ghs|ghu)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"),
    "aws": re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "slack": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"),
    "bearer": re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._-]{16,}"), "pem": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "url-cred": re.compile(r"[a-z]+://[^/\s:@]+:[^/\s@]+@"),
    "url-key": re.compile(r"(?i)[?&](api[_-]?key|key|token|access_token|secret|auth)=[^&\s\"]{8,}"),
    "rpc-key": re.compile(r"(?i)(alchemy\.com/v2|infura\.io/v3|quiknode\.pro|ankr\.com/[a-z_]+)/[A-Za-z0-9_-]{16,}"),
    "kv-secret": re.compile(r"(?i)\b(private[_-]?key|secret|password|api[_-]?key)\b\s*[:=]\s*\S{8,}"),
}
PROMPT_KEYS = re.compile(r"(?i)^(prompt|messages|system|system_prompt|user_prompt|instructions|input)$")
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, f"{path}[]")
    else: yield path, o
total = 0
for f in sys.argv[1:]:
    findings, keys, hexpaths = [], Counter(), Counter()
    for n, line in enumerate(open(f), 1):
        if not line.strip(): continue
        for path, v in walk(json.loads(line)):
            last = path.split(".")[-1].replace("[]", "")
            keys[path] += 1
            if PROMPT_KEYS.match(last): findings.append((n, path, "prompt-like field", str(v)[:60]))
            if not isinstance(v, str): continue
            if HEX64.match(v):
                hexpaths[path] += 1
                if not HASHY.search(last): findings.append((n, path, "64-hex under non-hash field", v[:12] + "…"))
            for name, rx in TOKENS.items():
                if rx.search(v): findings.append((n, path, name, rx.search(v).group(0)[:16] + "…"))
    print(f"== {f}: {sum(1 for _ in open(f))} rows; 64-hex fields: {dict(hexpaths)}")
    long_text = sorted({p for p in keys if p.split('.')[-1] in ('text','explanation','reason','content','body')})
    print("   free-text fields:", long_text)
    print("   findings:", len(findings))
    for x in findings[:20]: print("   ", x)
    total += len(findings)
sys.exit(1 if total else 0)
