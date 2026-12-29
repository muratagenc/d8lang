"""D8 codec: build the encoding prompt, check a model's D8 reply, keep English alongside, fall back safely.

The library never calls a model itself: the caller sends `encode_prompt(...)` to any model it likes and passes the reply
to `finish(...)`. Every result is an Envelope that holds the English text (always) and the D8 text (when it passed the
checks), plus the codebook version and hash. `render(env, lang=True)` gives what to show a model.

Checks (structured, so a caller can repair, retry or fall back):
- reply_not_json / empty: the reply could not be read
- unknown_act: a line does not start with a codebook act, phrase or operator (or KEEP), after an optional #id
  (a literal "ACT " prefix copied from the codebook is removed first, see repair)
- negation_lost: the D8 text has fewer negations (NOT, never, dissent, reject, missing, wrong) than the English
- hedge_lost (a recommend/ask line counts as keeping an advice "should"): the D8 text has fewer hedges (may, might, could, should, probably, ...) than the English, so a
  tentative claim may have become a firm one ("may fail" -> "fails")
- not_shorter: the D8 text is not shorter than the English (by bytes), so it would cost more than it saves
Missing atoms are not an error: the atom guard appends them on a KEEP line (counted in `guard_added`).
"""
from __future__ import annotations
import dataclasses
import json
import re

from . import atoms, codebook

ENCODE_PROMPT = """Rewrite the message below in the D8 language defined by the codebook, as short as possible.
Keep every fact, decision, disagreement and question. Copy VERBATIM every file:line citation, number, identifier
and [tag]. Keep every negation (use NOT) and every hedge word (may, might, could, should, probably) as written.
Copy code VERBATIM between ``` fences (code lines are not D8 lines).
Start every other line with a codebook word itself, e.g.:
bug cache key NOT has session id room.py:812
dissent #c2 BUT measure first
Reply with ONE line of JSON only, no code fence: {{"d8": "..."}}  (use \\n between D8 lines)

=== D8 CODEBOOK
{codebook}
=== MESSAGE
{text}
"""

# The terse-English CONTROL arm of the study (docs/PREREGISTRATION.md): same rules, no codebook. Any language must beat it.
TERSE_PROMPT = """Rewrite the message below in the shortest clear English you can.
Keep every fact, decision, disagreement and question. Copy VERBATIM every file:line citation, number, identifier
and [tag]. Keep every negation and every hedge word (may, might, could, should, probably) as written.
Reply with ONE line of JSON only, no code fence: {{"terse": "..."}}

=== MESSAGE
{text}
"""

_LINE = re.compile(r"^\s*(?:(#[\w.-]+)\s+)?([A-Za-z]+)\b(.*)$")


@dataclasses.dataclass
class Problem:
    kind: str
    line: int = 0          # 1-based line of the D8 text, 0 = whole message
    text: str = ""


@dataclasses.dataclass
class Envelope:
    en: str
    d8: str | None
    version: str
    hash: str
    guard_added: int = 0
    rejected: str | None = None                     # the candidate that failed the checks (analysis only)
    problems: list[Problem] = dataclasses.field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.d8 is not None

    def to_dict(self) -> dict:
        d = dataclasses.asdict(self)
        d["ok"] = self.ok
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Envelope":
        return cls(en=d["en"], d8=d.get("d8"), version=d["version"], hash=d["hash"],
                   guard_added=int(d.get("guard_added", 0)), rejected=d.get("rejected"),
                   problems=[Problem(**p) for p in d.get("problems", [])])


def encode_prompt(text: str, version: str = codebook.DEFAULT, form: str = "d8") -> str:
    """form "d8" (the language) or "terse" (the terse-English control: same checks except the D8 line grammar)."""
    if form == "terse":
        return TERSE_PROMPT.format(text=text)
    return ENCODE_PROMPT.format(codebook=codebook.get(version), text=text)


def read_reply(reply: str, key: str = "d8") -> str | None:
    """The `key` value from a model reply (tolerates code fences and text around the JSON). None if absent."""
    s = (reply or "").strip()
    for cand in [s, *re.findall(r"\{.*\}", s, re.S)]:
        cand = re.sub(r"^```\w*\s*|\s*```$", "", cand.strip())
        try:
            v = json.loads(cand)
        except ValueError:
            continue
        if isinstance(v, dict) and isinstance(v.get(key), str):
            return v[key]
    return None


def check(d8: str, version: str = codebook.DEFAULT) -> list[Problem]:
    """Line-level grammar check: each non-empty line starts with [#id] then an act or phrase keyword of the codebook
    (or an operator, or KEEP, the atom guard's line)."""
    known = codebook.keywords(version) | {"keep"}
    out = []
    fenced = False
    for i, line in enumerate(d8.splitlines(), 1):
        if line.strip().startswith("```"):        # code between fences is verbatim evidence, not D8 lines
            fenced = not fenced
            continue
        if fenced or not line.strip():
            continue
        m = _LINE.match(line)
        if not m or m.group(2).lower() not in known:
            out.append(Problem("unknown_act", i, line.strip()[:80]))
    return out


def repair(d8: str) -> str:
    """Safe, mechanical repairs only: drop a literal "ACT " some models copy from the codebook's "ACT [args]"."""
    return "\n".join(re.sub(r"^(\s*(?:#[\w.-]+\s+)?)ACT\s+(?=[A-Za-z])", r"\1", ln) for ln in d8.splitlines())


def finish(source: str, reply: str, version: str = codebook.DEFAULT, *, require_shorter: bool = True,
           max_unknown: int = 0, form: str = "d8") -> Envelope:
    """Turn a model's encoding reply into an Envelope. Fails closed: any problem -> d8=None (English is used).
    form "terse": the reply's "terse" text gets every check except the D8 line grammar (version is then "terse")."""
    terse = form == "terse"
    env = Envelope(en=source, d8=None, version="terse" if terse else version,
                   hash="-" if terse else codebook.digest(version))
    d8 = read_reply(reply, "terse" if terse else "d8")
    if d8 is None:
        env.problems.append(Problem("reply_not_json", 0, (reply or "")[:80]))
        return env
    d8 = repair(d8).strip()
    if not d8:
        env.problems.append(Problem("empty"))
        return env
    guarded = atoms.guard(source, d8)
    env.guard_added = len(atoms.missing(source, d8))
    problems = [] if terse else check(guarded, version)
    if len(problems) <= max_unknown:
        problems = []
    if codebook.negations(guarded) < atoms.negations(source):
        problems.append(Problem("negation_lost", 0, f"{codebook.negations(guarded)} < {atoms.negations(source)}"))
    kept = atoms.hedges(guarded) if terse else codebook.hedges(guarded)
    if kept < atoms.hedges(source):
        problems.append(Problem("hedge_lost", 0, f"{kept} < {atoms.hedges(source)}"))
    if require_shorter and len(guarded.encode()) >= len(source.encode()):
        problems.append(Problem("not_shorter", 0, f"{len(guarded.encode())} >= {len(source.encode())} bytes"))
    env.problems = problems
    if not problems:
        env.d8 = guarded
    else:
        env.rejected = guarded                      # kept for analysis only; never shown to a model
    return env


def plain(text: str, version: str = codebook.DEFAULT) -> Envelope:
    """An English-only envelope (e.g. lang off, or text too short to be worth encoding)."""
    return Envelope(en=text, d8=None, version=version, hash=codebook.digest(version))


def render(env: Envelope, lang: bool = True) -> str:
    """What a model is shown: D8 when lang is on and the encoding passed, else English."""
    return env.d8 if (lang and env.d8) else env.en
