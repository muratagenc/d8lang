"""Experiment C: claim ledger instead of the full debate history.
Usage: python3 b05_ledger.py DEBATE.txt LEDGER.txt BACKEND...
LEDGER.txt holds two blocks starting with lines LEDGER-EN and LEDGER-D8.
Reports tokens of the full history vs each ledger, and atom keep-rate (cites, numbers, tags) vs the full debate."""
from __future__ import annotations
import json, re, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from count_tokens import count
from b05_eval import atoms

deb = open(sys.argv[1]).read()
raw = open(sys.argv[2]).read()
i_d8 = raw.rfind("LEDGER-D8"); i_en = raw.rfind("LEDGER-EN", 0, i_d8)   # last complete pair (models may print drafts)
en, d8 = raw[i_en:i_d8].strip(" `\n"), raw[i_d8:].strip(" `\n")
A = atoms(deb)
out = {"atoms_in_debate": len(A)}
for name, t in (("ledger_en", en), ("ledger_d8", d8)):
    miss = sorted(a for a in A if a not in t)
    out[name + "_atom_keep"] = round(1 - len(miss) / max(len(A), 1), 3)
    out[name + "_missing_sample"] = miss[:8]
for b in sys.argv[3:]:
    h, e, d = count(b, deb), count(b, en), count(b, d8)
    out[b] = {"history": h, "ledger_en": e, "ledger_d8": d, "en_vs_history": round(e / h, 3),
              "d8_vs_history": round(d / h, 3), "d8_vs_en": round(d / e, 3)}
print(json.dumps(out))
