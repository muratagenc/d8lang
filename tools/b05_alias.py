"""Experiment B: lossless session alias tables for file paths (deterministic, no model calls).

Within one session (one source debate), every distinct file path cited is replaced by a short alias f1, f2, ...
The alias table is sent once per session and charged in full. Decoding the table restores the text exactly.
Usage: python3 b05_alias.py CORPUS ENCODINGS BACKEND...
"""
from __future__ import annotations
import json, re, statistics, sys
from collections import defaultdict
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from count_tokens import count

PATH = re.compile(r"(?<![\w/.])(?:[\w-]+/)*[\w-]+\.(?:py|md|json|jsonl|txt|sh|log|toml|yml|yaml|cfg)\b")


def alias(texts):
    seen = {}
    for t in texts:
        for p in PATH.findall(t):
            if p not in seen and len(p) > 6:
                seen[p] = f"f{len(seen) + 1}"
    table = "FILES " + " ".join(f"{a}={p}" for p, a in seen.items()) if seen else ""
    out = []
    for t in texts:
        for p in sorted(seen, key=len, reverse=True):
            t = re.sub(r"(?<![\w/.])" + re.escape(p) + r"\b", seen[p], t)
        out.append(t)
    def decode(s):
        for p, a in sorted(seen.items(), key=lambda x: -len(x[1])):
            s = re.sub(r"\b" + a + r"\b", p, s)
        return s
    return table, out, decode


def main(corpus, enc, *backends):
    src = {j["id"]: j for j in map(json.loads, open(corpus))}
    rows = {j["id"]: j for j in map(json.loads, open(enc))}
    sessions = defaultdict(list)
    for i in sorted(rows):
        sessions[src[i]["file"]].append(i)
    res = {b: defaultdict(int) for b in backends}
    roundtrip_ok = True
    for f, ids in sessions.items():
        arms = {"en": [src[i]["text"] for i in ids], "terse": [rows[i]["terse"] for i in ids], "d8": [rows[i]["d8"] for i in ids]}
        for arm, texts in arms.items():
            table, short, dec = alias(texts)
            roundtrip_ok &= all(dec(s) == t for s, t in zip(short, texts) if "f1" not in t)
            for b in backends:
                res[b][arm] += sum(count(b, t) for t in texts)
                res[b][arm + "+alias"] += sum(count(b, t) for t in short) + (count(b, table) if table else 0)
    out = {"sessions": len(sessions), "turns": len(rows), "alias_roundtrip_ok": roundtrip_ok}
    for b in backends:
        r = res[b]; out[b] = {k: v for k, v in r.items()}
        out[b]["ratios_vs_en"] = {k: round(v / r["en"], 3) for k, v in r.items()}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
