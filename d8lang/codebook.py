"""Versioned D8 codebooks. A codebook is plain text that is shown to every model that writes or reads D8.

Each version is frozen once published: its sha256 hash goes into every envelope, so results and prompt caches stay
reproducible. A change, however small, is a new version.

- D8v1: the codebook of the pilot study (technical report v0.1), unchanged.
- D8v1.1: D8v1 plus MEMORY forms: one stored item per line with optional typed fields (status, holders, cites, source,
  expiry), so team memory, claim ledgers and reminders use the same language as live messages.
"""
from __future__ import annotations
import hashlib
import re

D8V1 = (
    'D8v1. One statement per line: ACT [args]. #id = earlier claim. Atoms verbatim: file:line cites, numbers, NOT, '
    'tags like [unverified]. "quotes" only if no key fits.\n'
    "ACTS: role speaker stance; read files consulted; claim assert point; note an observation; bug concrete defect; "
    "risk stated concern; recommend give advice; ask request action; answer reply question; gate hard rule; "
    "drop abandon if; keep retain this; measure define metric; choose pick option; if condition holds; "
    "so then consequence; cite supporting evidence; ok holds true; fail is broken; fix proposed repair.\n"
    "OPS: NOT negation; AND both; OR either; IF when; THEN next; BUT contrast; VS versus; via by means; "
    "per according to; off disabled.\n"
    "PHRASES: agree I agree; dissent I disagree; however but still; hence therefore; because for reason; "
    "unless except if; only exclusively; never no time; already previously; instead in place; default unless opted; "
    "fallback safe retry; reject refuse this; accept take ok; verbatim copy exactly; constraint stated limit; "
    "evidence supporting cite; missing not present; wrong incorrect; given assuming that."
)

MEMORY_FORMS = (
    "\nMEMORY: one stored item per line: #id ACT body | field value | field value. Fields are optional, in any order: "
    "st status (agreed, disputed, open, refuted, verified, done); by holders (comma list); cite evidence atoms; "
    "how how it was checked; src where it came from (session, file, person); exp valid until (YYYY-MM-DD). "
    "Same ACTS as messages."
)

CODEBOOKS: dict[str, str] = {
    "D8v1": D8V1,
    "D8v1.1": D8V1.replace("D8v1.", "D8v1.1.", 1) + MEMORY_FORMS,
}
DEFAULT = "D8v1.1"

STATUSES = ("agreed", "disputed", "open", "refuted", "verified", "done")
FIELDS = ("st", "by", "cite", "how", "src", "exp")


def get(version: str = DEFAULT) -> str:
    try:
        return CODEBOOKS[version]
    except KeyError:
        raise KeyError(f"unknown D8 codebook version {version!r}; known: {', '.join(CODEBOOKS)}") from None


def digest(version: str = DEFAULT) -> str:
    """Short sha256 of the codebook text (12 hex digits): goes into every envelope."""
    return hashlib.sha256(get(version).encode("utf-8")).hexdigest()[:12]


def acts(version: str = DEFAULT) -> tuple[str, ...]:
    """The act keywords a line may start with (lower case)."""
    m = re.search(r"^ACTS:(.*)$", get(version), re.M)
    if m is None:
        raise ValueError(f"codebook {version} has no ACTS line")
    return tuple(part.strip().split()[0].lower() for part in m.group(1).rstrip(".").split(";") if part.strip())


def phrases(version: str = DEFAULT) -> tuple[str, ...]:
    """The phrase keywords (lower case). Models also start lines with them ("dissent ...", "agree #c2")."""
    m = re.search(r"^PHRASES:(.*)$", get(version), re.M)
    if m is None:
        return ()
    return tuple(part.strip().split()[0].lower() for part in m.group(1).rstrip(".").split(";") if part.strip())


def ops(version: str = DEFAULT) -> tuple[str, ...]:
    """The operator keywords (lower case). A line may start with one ("BUT missing: ...")."""
    m = re.search(r"^OPS:(.*)$", get(version), re.M)
    if m is None:
        return ()
    return tuple(part.strip().split()[0].lower() for part in m.group(1).rstrip(".").split(";") if part.strip())


def keywords(version: str = DEFAULT) -> frozenset[str]:
    """Every word a D8 line may start with: acts, phrases, operators (lower case)."""
    return frozenset(acts(version)) | frozenset(phrases(version)) | frozenset(ops(version))


# Codebook words whose meaning includes a negation ("dissent" = I disagree, "missing" = not present). Counted with
# NOT/never when checking that an encoding kept every negation of its English source.
NEGATIVE_WORDS = ("dissent", "reject", "missing", "wrong")


def negations(d8: str) -> int:
    from . import atoms
    return atoms.negations(d8) + len(re.findall(r"\b(?:" + "|".join(NEGATIVE_WORDS) + r")\b", d8))


# Acts that carry an advice "should" ("grok should fix it" -> "recommend grok fix it"): each such line counts as one
# kept hedge. Found in study E1 pilot 2: 10 of 14 "lost" hedges were advice-should turned into recommend lines.
ADVICE_ACTS = ("recommend", "ask")


def hedges(d8: str) -> int:
    from . import atoms
    lines = sum(1 for ln in d8.splitlines()
                if re.match(r"^\s*(?:#[\w.-]+\s+)?(?:" + "|".join(ADVICE_ACTS) + r")\b", ln, re.I))
    return atoms.hedges(d8) + lines


def system_prompt(version: str = DEFAULT) -> str:
    """The block that teaches a model to READ (and write) D8: put it in a shared, cacheable prompt prefix."""
    return (f"=== D8 LANGUAGE ({version}, {digest(version)}) ===\n"
            "Some messages and memory below are written in D8, a compact notation. Read them as the English they "
            "stand for. Atoms (cites, numbers, NOT, [tags]) are exact.\n" + get(version) + "\n=== END D8 ===")
