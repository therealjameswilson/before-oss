"""Bounded, read-only Army name lookup for independently reviewing a mismatch.

Names and digit-difference counts are leads, never verified identity links.
The public result type deliberately has no field that can hold a card's
protected identifier, address, or the source record's raw text.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
import hashlib
from pathlib import Path
import re
from typing import Mapping
from zipfile import ZipFile

from .army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_RECORD_LENGTH,
    _card_context, _field, _tokens,
)


@dataclass(frozen=True)
class NameProbe:
    name: tuple[str, ...]
    protected_field: str = field(default="",repr=False)  # comparison only, never emitted
    require_all_tokens: bool = True


@dataclass(frozen=True)
class NameLead:
    name: str
    entry_code: str
    card_layout: str
    nativity_code: str
    birth_year_code: str
    occupation_code: str
    digit_differences: int | None


def _probe_card(record: bytes, query: NameProbe) -> NameLead | None:
    name = " ".join(_field(record,8,32).split())
    tokens = tuple(_tokens(name))
    if not (tokens == query.name if query.require_all_tokens else tokens[:len(query.name)] == query.name):
        return None
    layout, nativity, year, occupation = _card_context(record)
    indexed, card = query.protected_field, _field(record,0,8)
    differences = None
    if len(indexed) == len(card) == 8 and indexed.isascii() and indexed.isdigit() and card.isdigit():
        differences = sum(a != b for a,b in zip(indexed,card))
    return NameLead(name,_field(record,41,47),layout,nativity,year,occupation,differences)


def scan_name_leads(path: Path, probes: Mapping[str, NameProbe]) -> dict[str, list[NameLead]]:
    """Return at most 40 card observations per probe from the pinned ZIP payload."""
    if not 1 <= len(probes) <= 24:
        raise ValueError("Use a bounded batch of 1 to 24 name probes.")
    groups: dict[bytes, list[tuple[str, NameProbe]]] = defaultdict(list)
    matches: dict[str, list[NameLead]] = {key:[] for key in probes}
    for key, probe in probes.items():
        if len(probe.name) < 2 or tuple(_tokens(" ".join(probe.name))) != probe.name:
            raise ValueError("Provide normalized surname-and-given-name tokens; optionally include initials.")
        groups[probe.name[0].encode("ascii")].append((key,probe))
    digest = hashlib.sha256()
    ordinal = 0
    with ZipFile(path) as archive, archive.open(ARMY_BULK_MEMBER) as payload:
        for ordinal, record in enumerate(payload,1):
            if len(record) != ARMY_RECORD_LENGTH or record[-2:] != b"\r\n":
                raise ValueError("Invalid record width or terminator in Army file.")
            digest.update(record)
            # The first name-field token is a fast prefilter only. The full
            # historical spelling is tokenized again before accepting a lead.
            first = record[8:32].lstrip().split(b" ",1)[0].upper()
            if first and not first.isalnum():
                token = re.search(rb"[A-Z0-9]+",first)
                first = token[0] if token else b""
            for key, probe in groups.get(first,()):
                hit = _probe_card(record,probe)
                if hit is not None:
                    if len(matches[key]) >= 40:
                        raise ValueError("Name probe yielded too many leads; add a middle initial.")
                    matches[key].append(hit)
    if ordinal != ARMY_BULK_RECORDS or digest.hexdigest() != ARMY_BULK_SHA256:
        raise ValueError("Army payload provenance failed; no leads returned.")
    return matches
