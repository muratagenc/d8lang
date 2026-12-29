"""D8 memory forms (codebook D8v1.1): one stored item per line, with optional typed fields.

    #c3 claim cache key misses session id | st disputed | by alice,bob | cite room.py:812 | src s20261228 | exp 2027-01-31

Used for team memory, claim ledgers, findings and reminders, so stored knowledge is as compact as live messages.
These lines are built and read by code (no model needed), so they are always valid D8. The English form is kept
alongside by the caller (an Envelope, or a text column for search).
"""
from __future__ import annotations
import dataclasses
import datetime as dt
import re

from . import codebook

_ID = re.compile(r"^#[\w.-]+$")


@dataclasses.dataclass
class Item:
    id: str
    act: str
    body: str
    st: str | None = None
    by: tuple[str, ...] = ()
    cite: tuple[str, ...] = ()
    how: str | None = None
    src: str | None = None
    exp: str | None = None          # YYYY-MM-DD

    def expired(self, today: dt.date | None = None) -> bool:
        return bool(self.exp) and dt.date.fromisoformat(self.exp) < (today or dt.date.today())


def _clean(s: str) -> str:
    return " ".join(str(s).replace("|", "/").split())       # one line, no field separator inside values


def format_item(item: Item, version: str = codebook.DEFAULT) -> str:
    if not _ID.match(item.id):
        raise ValueError(f"memory id must look like #c3, got {item.id!r}")
    if item.act.lower() not in codebook.acts(version):
        raise ValueError(f"unknown act {item.act!r} for {version}")
    if item.st is not None and item.st not in codebook.STATUSES:
        raise ValueError(f"unknown status {item.st!r}; use one of {', '.join(codebook.STATUSES)}")
    if item.exp:
        dt.date.fromisoformat(item.exp)
    parts = [f"{item.id} {item.act.lower()} {_clean(item.body)}"]
    for name, val in (("st", item.st), ("by", ",".join(_clean(x) for x in item.by)),
                      ("cite", " ".join(_clean(x) for x in item.cite)), ("how", item.how), ("src", item.src),
                      ("exp", item.exp)):
        if val:
            parts.append(f"{name} {_clean(val)}")
    return " | ".join(parts)


def parse_item(line: str) -> Item:
    head, *fields = [p.strip() for p in line.strip().split("|")]
    m = re.match(r"^(#[\w.-]+)\s+(\w+)\s*(.*)$", head)
    if not m:
        raise ValueError(f"not a D8 memory line: {line[:80]!r}")
    item = Item(id=m.group(1), act=m.group(2).lower(), body=m.group(3))
    for f in fields:
        name, _, val = f.partition(" ")
        if name not in codebook.FIELDS:
            raise ValueError(f"unknown memory field {name!r} in {line[:80]!r}")
        if name == "by":
            item.by = tuple(x for x in val.split(",") if x)
        elif name == "cite":
            item.cite = tuple(val.split())
        else:
            setattr(item, name, val.strip())
    return item


def block(items, version: str = codebook.DEFAULT, today: dt.date | None = None) -> str:
    """Render items (expired ones left out) as one D8 memory block."""
    return "\n".join(format_item(i, version) for i in items if not i.expired(today))
