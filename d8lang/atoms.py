"""Atoms: the parts of a message that must survive any re-encoding verbatim.

Atoms are file:line cites, numbers and bracket tags. `guard()` makes the keep-rate 100% by construction: any atom of the
source that is missing from the encoded text is appended on one KEEP line, so no encoder (human or model) can drop
evidence silently. The cost of the guard is exactly the tokens of the missing atoms.
"""
from __future__ import annotations
import re

CITE = re.compile(r"[\w./-]+\.\w+:\d+(?:[-,]\d+)*")
NUM = re.compile(r"(?<![\w.:#-])\d+(?:\.\d+)?%?(?![\w])")
TAG = re.compile(r"\[[a-z][a-z -]*\]")
NEG = re.compile(r"\b(?:not|never|no|cannot)\b|n't\b", re.I)
HEDGE = re.compile(r"\b(?:may|might|could|should|maybe|perhaps|possibly|probably|likely|unclear|unverified|seems?)\b", re.I)


def extract(text: str) -> list[str]:
    """Distinct atoms in order of first appearance."""
    seen: dict[str, None] = {}
    for m in sorted([*CITE.finditer(text), *NUM.finditer(text), *TAG.finditer(text)], key=lambda m: m.start()):
        seen.setdefault(m.group(0), None)
    return list(seen)


def missing(source: str, encoded: str) -> list[str]:
    return [a for a in extract(source) if a not in encoded]


def keep_rate(source: str, encoded: str) -> float:
    a = extract(source)
    return 1.0 if not a else 1 - len(missing(source, encoded)) / len(a)


def guard(source: str, encoded: str) -> str:
    """Return `encoded` with every missing atom appended on a KEEP line (keep_rate becomes 1.0)."""
    miss = missing(source, encoded)
    return encoded if not miss else encoded.rstrip("\n") + "\nKEEP " + " ".join(miss)


def negations(text: str) -> int:
    return len(NEG.findall(text))


def hedges(text: str) -> int:
    """Words that weaken a claim ("may fail" is not "fails"). An encoding must not have fewer."""
    return len(HEDGE.findall(text))
