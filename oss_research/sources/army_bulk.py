"""Conservative, resumable identity triage against NARA's Army bulk file.

The Electronic Army Serial Number Merged File is an official, separately
downloaded bulk-data source, not a Catalog API response. A matching private
identifier is only a candidate until the name and archival context are
reviewed. In particular, its civilian-occupation field is not an employer.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import unicodedata
import uuid
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import BinaryIO
from zipfile import BadZipFile, ZipFile

from ..constants import NAMESPACE_GENERIC
from ..db import utc_now

ARMY_BULK_URL = "https://catalog.archives.gov/id/1263923"
ARMY_BULK_NAID = "1263923"
ARMY_BULK_SHA256 = "db10dbf90f0ef95dc327b0e8f8f0489923941b65399cf79bba71ac4b45d07e5b"
ARMY_BULK_BYTES = 837_221_112
ARMY_BULK_ARCHIVE_SHA256 = "80c46e83937c6483d11def47fbb1629cab0ac135694fdfa09268b66d826f1066"
ARMY_BULK_ARCHIVE_BYTES = 185_043_578
ARMY_BULK_MEMBER = "ASNEF.FIN.DAT"
ARMY_BULK_RECORDS = 9_200_232
ARMY_RECORD_LENGTH = 91
ADAPTER_VERSION = "army-bulk-identity-v1"
WAAC_PREFIX_VERSION = "army-bulk-waac-prefix-v1"
WAAC_PRINTED_PREFIX_VERSION = "army-bulk-waac-printed-prefix-v1"
EXACT_BASIS = "exact_eight_digit"
RESTORED_BASIS = "waac_prefix_restored"
PRINTED_BASIS = "waac_prefix_as_printed"
ADAPTER_FOR_BASIS = {
    EXACT_BASIS: ADAPTER_VERSION,
    RESTORED_BASIS: WAAC_PREFIX_VERSION,
    PRINTED_BASIS: WAAC_PRINTED_PREFIX_VERSION,
}


@dataclass(frozen=True)
class IndexedRow:
    person_id: str
    source_record_id: str
    source_page: int
    source_row_number: int
    surname: str
    given: str
    middle: str
    identifier: bytes
    shared_identifier: bool
    comparison_basis: str = EXACT_BASIS


@dataclass(frozen=True)
class Candidate:
    person_id: str
    source_record_id: str
    ordinal: int
    indexed_name: str
    army_name: str
    alignment: str
    shared_identifier: bool
    entry_date_code: str
    grade_code: str
    occupation_code: str
    comparison_basis: str = EXACT_BASIS
    card_layout: str = "enlistment"
    nativity_code: str = ""
    birth_year_code: str = ""

    @property
    def adapter_version(self) -> str:
        return ADAPTER_FOR_BASIS[self.comparison_basis]

    @property
    def candidate_id(self) -> str:
        # The stable ID contains no service number and survives a display-name edit.
        value = f"{self.adapter_version}:{self.person_id}:{self.source_record_id}:{self.ordinal}"
        return str(uuid.uuid5(uuid.UUID(NAMESPACE_GENERIC), value))


def _tokens(value: str) -> list[str]:
    ascii_value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    return re.findall(r"[A-Z0-9]+", ascii_value.upper())


def conflict_triage(indexed_name: str, army_name: str, alignment: str) -> str:
    """Explain a stored name conflict for *private review*, never identity promotion.

    The index and Army file often differ only in surname spacing (for example,
    DE VICO/DEVICO). Collapsing punctuation and whitespace helps route those
    leads, but is insufficient to establish that the two people are identical.
    The original name-alignment assessment and both source spellings are kept.
    """
    if alignment != "name_conflict":
        return "not_a_name_conflict"
    indexed = "".join(_tokens(indexed_name))
    army = "".join(_tokens(army_name))
    if indexed and army and indexed == army:
        return "spacing_or_punctuation_only"
    return "substantive_name_difference"


def _alignment(indexed: IndexedRow, army_name: str) -> str:
    army = _tokens(army_name)
    surname = _tokens(indexed.surname)
    given = _tokens(indexed.given)
    if not surname or not given or army[: len(surname)] != surname:
        return "name_conflict"
    remaining = army[len(surname) :]
    if not remaining or remaining[0] != given[0]:
        return "name_conflict"
    middle = _tokens(indexed.middle)
    if middle and middle != ["NMI"]:
        army_middle = remaining[1:]
        if not army_middle:
            return "surname_given_only"
        if army_middle[0][0] != middle[0][0]:
            return "middle_disagreement"
    return "name_agrees"


def _eligible_rows(
    connection: sqlite3.Connection,
    *,
    source_page: int | None = None,
    row_start: int | None = None,
    row_end: int | None = None,
    include_waac_prefix: bool = False,
) -> tuple[dict[bytes, list[IndexedRow]], int]:
    rows = list(
        connection.execute(
            """
            SELECT l.person_id, s.source_record_id, s.source_page,
                   s.source_row_number, s.last_name, s.first_name,
                   s.middle_name_or_initial, s.serial_number_normalized
            FROM source_records s
            JOIN person_source_links l ON l.source_record_id = s.source_record_id
            ORDER BY s.source_page, s.source_row_number, l.person_id
            """
        )
    )
    raw: dict[bytes, list[tuple[sqlite3.Row, str]]] = defaultdict(list)
    for row in rows:
        identifier = (row["serial_number_normalized"] or "").strip()
        if len(identifier) == 8 and identifier.isascii() and identifier.isdigit():
            raw[identifier.encode("ascii")].append((row, EXACT_BASIS))
        elif include_waac_prefix and re.fullmatch(r"[0-9]{6}", identifier):
            raw[("A-" + identifier).encode("ascii")].append((row, RESTORED_BASIS))
        elif include_waac_prefix and re.fullmatch(r"A-?[0-9]{6}", identifier):
            raw[("A-" + identifier[-6:]).encode("ascii")].append((row, PRINTED_BASIS))
    eligible: dict[bytes, list[IndexedRow]] = {}
    for identifier, members in raw.items():
        shared = len({row["person_id"] for row, _ in members}) > 1
        selected = [
            IndexedRow(
                person_id=row["person_id"],
                source_record_id=row["source_record_id"],
                source_page=row["source_page"],
                source_row_number=row["source_row_number"],
                surname=row["last_name"] or "",
                given=row["first_name"] or "",
                middle=row["middle_name_or_initial"] or "",
                identifier=identifier,
                shared_identifier=shared,
                comparison_basis=basis,
            )
            for row, basis in members
            if (
                source_page is None
                or (
                    row["source_page"] == source_page
                    and (row_start is None or row["source_row_number"] >= row_start)
                    and (row_end is None or row["source_row_number"] <= row_end)
                )
            )
        ]
        if selected:
            eligible[identifier] = selected
    return eligible, sum(map(len, eligible.values()))


def _file_sha256(handle: BinaryIO) -> str:
    digest = hashlib.sha256()
    while chunk := handle.read(1024 * 1024):
        digest.update(chunk)
    return digest.hexdigest()


def _field(row: bytes, start: int, end: int) -> str:
    return row[start:end].decode("ascii", "replace").strip()


def _card_context(row: bytes) -> tuple[str, str, str, str]:
    """Return layout, nativity, birth year and occupation from a checked card.

    NARA technical documentation, PDF images 45–46: an ERC punch in
    column 80 shifts these fields by one column. The context is private
    and is not included in stored candidate evidence by default.
    """
    shift = int(row[79:80] == b"3")
    return (
        "enlisted_reserve_corps" if shift else "enlistment",
        _field(row, 63 + shift, 65 + shift),
        _field(row, 65 + shift, 67 + shift),
        _field(row, 69 + shift, 72 + shift),
    )


def historical_entry_date(value: str) -> str:
    """Decode DDMMYY in the WWII enlistment corpus without a moving century."""
    if not re.fullmatch(r"[0-9]{6}", value):
        raise ValueError("Invalid historical Army entry date code.")
    day, month, year = (int(value[i:i + 2]) for i in (0, 2, 4))
    if not 38 <= year <= 46:
        raise ValueError("Army entry date is outside the 1938–1946 corpus.")
    return date(1900 + year, month, day).isoformat()


def historical_entry_date_for_review(value: str) -> str | None:
    """Retain a comparison without dating it when the original punch is invalid."""
    try:
        return historical_entry_date(value)
    except ValueError:
        return None


def _waac_name_agrees(indexed: IndexedRow, army_name: str) -> bool:
    """For reconstructed fields, require all name parts or matching initials."""
    surname = _tokens(indexed.surname)
    given = _tokens(indexed.given)
    middle = _tokens(indexed.middle)
    expected = given + ([] if middle == ["NMI"] else middle)
    actual = _tokens(army_name)
    if not surname or not given or len(given[0]) < 2 or actual[:len(surname)] != surname:
        return False
    actual = actual[len(surname):]
    return len(actual) == len(expected) and actual[0:1] == expected[0:1] and all(
        a == e or (a[0] == e[0] and min(len(a), len(e)) == 1)
        for a, e in zip(actual[1:], expected[1:], strict=True)
    )


def _scan_payload(
    handle: BinaryIO, indexed: dict[bytes, list[IndexedRow]],
) -> tuple[list[Candidate], int, str]:
    digest = hashlib.sha256()
    candidates: list[Candidate] = []
    records = 0
    for record in handle:
        records += 1
        if len(record) != ARMY_RECORD_LENGTH or record[-2:] != b"\r\n":
            raise ValueError(f"Army bulk file has an invalid 91-byte record at ordinal {records}")
        digest.update(record)
        members = indexed.get(record[:8])
        if not members:
            continue
        army_name = " ".join(_field(record, 8, 32).split())
        layout, nativity, birth_year, occupation = _card_context(record)
        waac_prefix = record.startswith(b"A-")
        for member in members:
            if waac_prefix and (
                _field(record, 47, 51) != "AUX"
                or _field(record, 51, 53) != "8W"
                or not _waac_name_agrees(member, army_name)
            ):
                continue
            candidates.append(
                Candidate(
                    person_id=member.person_id,
                    source_record_id=member.source_record_id,
                    ordinal=records,
                    indexed_name=" ".join(filter(None, (member.surname, member.given, member.middle))),
                    army_name=army_name,
                    alignment="name_agrees" if waac_prefix else _alignment(member, army_name),
                    shared_identifier=member.shared_identifier,
                    entry_date_code=_field(record, 41, 47),
                    grade_code=_field(record, 47, 51),
                    occupation_code=occupation,
                    comparison_basis=member.comparison_basis,
                    card_layout=layout,
                    nativity_code=nativity,
                    birth_year_code=birth_year,
                )
            )
    return candidates, records, digest.hexdigest()


def scan_army_bulk(path: Path, indexed: dict[bytes, list[IndexedRow]]) -> tuple[list[Candidate], int]:
    """Scan an uncompressed file. The matching command also verifies provenance."""
    with path.open("rb", buffering=1024 * 1024) as handle:
        candidates, records, _ = _scan_payload(handle, indexed)
    return candidates, records


def _verified_scan(
    path: Path, indexed: dict[bytes, list[IndexedRow]], expected_sha256: str,
) -> tuple[list[Candidate], int, str, dict[str, object]]:
    """Stream the pinned ZIP member or raw file without extracting to disk."""
    with path.open("rb", buffering=1024 * 1024) as handle:
        size = os.fstat(handle.fileno()).st_size
        if path.suffix.lower() == ".zip":
            if size != ARMY_BULK_ARCHIVE_BYTES:
                raise ValueError(f"Army bulk archive size mismatch: {size} bytes")
            archive_hash = _file_sha256(handle)
            if archive_hash != ARMY_BULK_ARCHIVE_SHA256:
                raise ValueError("Army bulk archive SHA-256 mismatch; no candidates were stored")
            try:
                with ZipFile(handle) as archive:
                    members = archive.infolist()
                    if (len(members) != 1 or members[0].filename != ARMY_BULK_MEMBER
                            or members[0].file_size != ARMY_BULK_BYTES):
                        raise ValueError("Army bulk archive has an unexpected member or uncompressed size")
                    with archive.open(members[0]) as payload:
                        candidates, records, digest = _scan_payload(payload, indexed)
            except BadZipFile as error:
                raise ValueError("Invalid Army bulk archive; no candidates were stored") from error
            input_details = {"input_format": "official_zip", "archive_sha256": archive_hash, "archive_bytes": size}
        else:
            if size != ARMY_BULK_BYTES:
                raise ValueError(f"Army bulk file size mismatch: {size} bytes")
            candidates, records, digest = _scan_payload(handle, indexed)
            input_details = {"input_format": "fixed_width"}
    if digest != expected_sha256:
        raise ValueError("Army bulk file SHA-256 mismatch; no candidates were stored")
    if records != ARMY_BULK_RECORDS:
        raise ValueError(f"Army bulk record-count mismatch: {records}")
    return candidates, records, digest, input_details


def match_army_bulk(
    connection: sqlite3.Connection,
    path: Path,
    *,
    max_candidates: int = 500,
    dry_run: bool = False,
    expected_sha256: str = ARMY_BULK_SHA256,
    source_page: int | None = None,
    row_start: int | None = None,
    row_end: int | None = None,
    include_waac_prefix: bool = False,
) -> dict[str, object]:
    """Scan once, checkpoint candidates in bounded idempotent batches.

    Existing candidate rows are never overwritten: a reviewer may already
    have accepted or rejected them. A repeat run scans the file again but
    inserts only the next uncheckpointed candidate rows.
    """
    if max_candidates < 1:
        raise ValueError("max_candidates must be at least one")
    if source_page is None and (row_start is not None or row_end is not None):
        raise ValueError("row bounds require source_page")
    if source_page is not None and source_page < 1:
        raise ValueError("source_page must be at least one")
    if row_start is not None and row_start < 1:
        raise ValueError("row_start must be at least one")
    if row_end is not None and row_end < 1:
        raise ValueError("row_end must be at least one")
    if row_start is not None and row_end is not None and row_start > row_end:
        raise ValueError("row_start cannot exceed row_end")
    if not path.is_file():
        raise FileNotFoundError(f"Army bulk file not found: {path}")
    indexed, eligible_row_count = _eligible_rows(
        connection,
        source_page=source_page,
        row_start=row_start,
        row_end=row_end,
        include_waac_prefix=include_waac_prefix,
    )
    candidates, records, actual_hash, input_details = _verified_scan(path, indexed, expected_sha256)
    existing_ids = {
        row[0]
        for row in connection.execute(
            "SELECT candidate_match_id FROM candidate_matches WHERE candidate_url = ?",
            (ARMY_BULK_URL,),
        )
    }
    remaining = [candidate for candidate in candidates if candidate.candidate_id not in existing_ids]
    selected = remaining[:max_candidates]
    if not dry_run:
        now = utc_now()
        with connection:
            for candidate in selected:
                restored = candidate.comparison_basis == RESTORED_BASIS
                if restored:
                    label = "WAAC prefix-restored identity lead — archival review required"
                elif candidate.comparison_basis == PRINTED_BASIS:
                    label = "WAAC printed-prefix identity lead — archival review required"
                elif candidate.alignment == "name_conflict":
                    label = "Army bulk identifier conflict — name differs"
                else:
                    label = "Army bulk identity lead — name/number review required"
                evidence = {
                    "adapter_version": candidate.adapter_version,
                    "source_record_id": candidate.source_record_id,
                    "bulk_file_naid": ARMY_BULK_NAID,
                    "bulk_record_ordinal": candidate.ordinal,
                    "indexed_name": candidate.indexed_name,
                    "army_name": candidate.army_name,
                    "name_alignment": candidate.alignment,
                    "private_identifier_agreement": not restored,
                    "identifier_comparison_basis": candidate.comparison_basis,
                    "identifier_shared_by_multiple_index_people": candidate.shared_identifier,
                    "army_entry_date_code": candidate.entry_date_code,
                    "army_grade_code": candidate.grade_code,
                    "civilian_occupation_code": candidate.occupation_code,
                    "limitation": (
                        "Identity review required. Army-entry civilian occupation "
                        "is neither a named employer nor an immediate pre-OSS affiliation."
                    ),
                }
                connection.execute(
                    """
                    INSERT INTO candidate_matches(
                        candidate_match_id, person_id, candidate_type,
                        candidate_label, candidate_url, candidate_identifier,
                        evidence_json, match_assessment, created_at, updated_at
                    ) VALUES (?, ?, 'identity', ?, ?, ?, ?, 'unreviewed', ?, ?)
                    ON CONFLICT(candidate_match_id) DO NOTHING
                    """,
                    (
                        candidate.candidate_id,
                        candidate.person_id,
                        label,
                        ARMY_BULK_URL,
                        f"NAID {ARMY_BULK_NAID}; bulk record ordinal {candidate.ordinal}",
                        json.dumps(evidence, sort_keys=True),
                        now,
                        now,
                    ),
                )
    matched_rows = {(c.source_record_id, c.person_id, c.comparison_basis) for c in candidates}
    considered_by_basis = defaultdict(set)
    matched_by_basis = defaultdict(set)
    for members in indexed.values():
        for row in members:
            considered_by_basis[row.comparison_basis].add(row.identifier)
            if (row.source_record_id, row.person_id, row.comparison_basis) in matched_rows:
                matched_by_basis[row.comparison_basis].add(row.identifier)
    return {
        "bulk_source_url": ARMY_BULK_URL,
        "bulk_file_sha256": actual_hash,
        "bulk_file_bytes": ARMY_BULK_BYTES,
        "bulk_records_scanned": records,
        "source_page": source_page,
        "row_start": row_start,
        "row_end": row_end,
        "eligible_index_rows": eligible_row_count,
        "eligible_index_people": len({row.person_id for members in indexed.values() for row in members}),
        "matched_private_identifiers": len(matched_by_basis[EXACT_BASIS]),
        "identifier_nonhits": len(considered_by_basis[EXACT_BASIS] - matched_by_basis[EXACT_BASIS]),
        "include_waac_prefix": include_waac_prefix,
        "waac_prefix_variants_considered": len(considered_by_basis[RESTORED_BASIS]),
        "waac_prefix_name_agreements": len(matched_by_basis[RESTORED_BASIS]),
        "waac_printed_prefix_fields_considered": len(considered_by_basis[PRINTED_BASIS]),
        "waac_printed_prefix_name_agreements": len(matched_by_basis[PRINTED_BASIS]),
        "identity_candidates_total": len(candidates),
        "name_agreement_candidates": sum(c.alignment == "name_agrees" for c in candidates),
        "surname_given_only_candidates": sum(c.alignment == "surname_given_only" for c in candidates),
        "middle_disagreement_candidates": sum(c.alignment == "middle_disagreement" for c in candidates),
        "name_conflict_candidates": sum(c.alignment == "name_conflict" for c in candidates),
        "shared_index_identifier_candidates": sum(c.shared_identifier for c in candidates),
        "already_checkpointed": len(candidates) - len(remaining),
        "candidates_checkpointed_this_run": 0 if dry_run else len(selected),
        "candidates_remaining": len(remaining) if dry_run else len(remaining) - len(selected),
        "dry_run": dry_run,
        "research_status_changes": 0,
        "employer_claims_created": 0,
        **input_details,
    }
