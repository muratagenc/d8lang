"""Pool per-encoder encodings: tokens per arm (several tokenizers) and atom keep-rate, raw and with the atom guard.
Usage: python3 multi_eval.py CORPUS.jsonl CODEBOOK.txt OUT.json ENC1.jsonl [ENC2.jsonl ...] -- BACKEND [BACKEND ...]
"""
from __future__ import annotations
import json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from count_tokens import count
from d8lang import atoms


def main(corpus, codebook, out, *rest):
    i = rest.index("--"); encs, backends = rest[:i], rest[i + 1:]
    src = {j["id"]: j["text"] for j in map(json.loads, open(corpus))}
    cache = {}
    def tok(b, t):
        k = (b, t)
        if k not in cache: cache[k] = count(b, t)
        return cache[k]
    res = {"codebook_tokens": {b: tok(b, open(codebook).read()) for b in backends}, "encoders": {}}
    for f in encs:
        rows = [json.loads(l) for l in open(f) if l.strip()]
        name = Path(f).stem; ok = [r for r in rows if r["ok"]]
        e = {"items": len(rows), "valid": len(ok), "valid_rate": round(len(ok) / max(len(rows), 1), 3),
             "median_seconds": statistics.median([r["seconds"] for r in rows]) if rows else None}
        for arm in ("terse", "d8"):
            e[arm + "_keep_raw_mean"] = round(statistics.mean(atoms.keep_rate(src[r["id"]], r[arm]) for r in ok), 3) if ok else None
            e[arm + "_keep_full"] = sum(atoms.keep_rate(src[r["id"]], r[arm]) == 1 for r in ok)
        for b in backends:
            en = sum(tok(b, src[r["id"]]) for r in ok)
            t = sum(tok(b, r["terse"]) for r in ok); d = sum(tok(b, r["d8"]) for r in ok)
            dg = sum(tok(b, atoms.guard(src[r["id"]], r["d8"])) for r in ok)
            tg = sum(tok(b, atoms.guard(src[r["id"]], r["terse"])) for r in ok)
            e[b] = {"en": en, "terse": t, "d8": d, "terse_guarded": tg, "d8_guarded": dg,
                    "terse/en": round(t / en, 3) if en else None, "d8/en": round(d / en, 3) if en else None,
                    "d8g/en": round(dg / en, 3) if en else None, "d8g/terseg": round(dg / tg, 3) if tg else None}
        res["encoders"][name] = e
        print(name, json.dumps(e), file=sys.stderr)
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
