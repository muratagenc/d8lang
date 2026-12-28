"""b0.5 gate evaluation: token counts (English vs terse English vs D8) + atom keep-rate.

Usage: python3 b05_eval.py CORPUS.jsonl ENCODINGS.jsonl CODEBOOK.txt BACKEND [BACKEND ...]
ENCODINGS lines: {"id": "t01", "d8": "...", "terse": "..."}
Atoms (must survive verbatim): file:line cites, numbers, [tags]. Negations are counted and reported, not gated.
"""
from __future__ import annotations
import json, re, statistics, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from count_tokens import count

CITE = re.compile(r"[\w./-]+\.\w+:\d+(?:[-,]\d+)*")
NUM = re.compile(r"(?<![\w.:#-])\d+(?:\.\d+)?%?(?![\w])")
TAG = re.compile(r"\[[a-z][a-z -]*\]")
NEG = re.compile(r"\b(?:not|never|no|NOT|cannot)\b|n't\b", re.I)


def atoms(t: str) -> set[str]:
    return set(CITE.findall(t)) | set(NUM.findall(t)) | set(TAG.findall(t))


def main(corpus, enc, codebook, *backends):
    src = {j["id"]: j for j in map(json.loads, open(corpus))}
    rows = [json.loads(l) for l in open(enc) if l.strip().startswith("{")]
    cb = open(codebook).read()
    out = {"codebook_tokens": {b: count(b, cb) for b in backends}, "turns": []}
    for r in rows:
        eng = src[r["id"]]["text"]; a = atoms(eng)
        row = {"id": r["id"], "atoms": len(a)}
        for arm in ("d8", "terse"):
            t = r[arm]; miss = sorted(a - {x for x in a if x in t})
            row[arm + "_keep"] = 1.0 if not a else round(1 - len(miss) / len(a), 3)
            row[arm + "_missing"] = miss[:10]
            row[arm + "_neg"] = len(NEG.findall(t))
        row["en_neg"] = len(NEG.findall(eng))
        for b in backends:
            row[b] = {"en": count(b, eng), "terse": count(b, r["terse"]), "d8": count(b, r["d8"])}
        out["turns"].append(row)
        print(json.dumps(row), file=sys.stderr)
    summ = {}
    for b in backends:
        T = [t[b] for t in out["turns"]]
        summ[b] = {"median_en": statistics.median(x["en"] for x in T),
                   "median_terse": statistics.median(x["terse"] for x in T),
                   "median_d8": statistics.median(x["d8"] for x in T),
                   "median_d8_vs_en": round(statistics.median(x["d8"] / x["en"] for x in T), 3),
                   "median_terse_vs_en": round(statistics.median(x["terse"] / x["en"] for x in T), 3),
                   "median_d8_vs_terse": round(statistics.median(x["d8"] / x["terse"] for x in T), 3),
                   "d8_wins_vs_terse": sum(x["d8"] < x["terse"] for x in T), "n": len(T)}
    out["summary"] = summ
    out["keep"] = {arm: {"turns_100pct": sum(t[arm + "_keep"] == 1.0 for t in out["turns"]),
                         "mean": round(statistics.mean(t[arm + "_keep"] for t in out["turns"]), 3)} for arm in ("d8", "terse")}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
