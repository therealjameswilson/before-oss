"""Recognize protected identifier values without changing the source rows."""
from __future__ import annotations

import re
import sqlite3


_RANK_IDENTIFIER = re.compile(r"[A-Za-z]{0,3}[ \t.-]*[0-9](?:[ \t.-]*[0-9]){4,9}")
_SEPARATORS = re.compile(r"[^A-Z0-9]")


def _clean(value: str) -> str:
    return _SEPARATORS.sub("", value.upper())


def rank_identifier_candidate(rank: str | None) -> str | None:
    """Protect a number-like rank cell even if its intended field is unverified."""
    if rank and _RANK_IDENTIFIER.fullmatch(rank.strip()):
        return _clean(rank)
    return None


def identifier_values(connection: sqlite3.Connection) -> tuple[set[str], set[str]]:
    """Collect normalized and formatted values for export and independent audit."""
    normalized: set[str] = set()
    formatted: set[str] = set()

    def record(raw: str | None, canonical: str) -> None:
        canonical = canonical.upper()
        normalized.add(canonical)
        raw = (raw or "").strip()
        if raw and raw.upper() != canonical and _clean(raw) == canonical:
            formatted.add(raw)

    for raw, canonical in connection.execute(
        """SELECT DISTINCT serial_number_raw, serial_number_normalized
           FROM source_records WHERE length(serial_number_normalized) >= 5"""
    ):
        record(raw, canonical)
    for (rank,) in connection.execute("SELECT DISTINCT rank_raw FROM source_records WHERE rank_raw IS NOT NULL"):
        if candidate := rank_identifier_candidate(rank):
            record(rank, candidate)
    return normalized, formatted
