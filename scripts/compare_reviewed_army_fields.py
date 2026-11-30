"""Read-only, number-free review evidence for a bounded OSS index page range.

This diagnostic does not create attempts, candidates, classifications, or
claims. Raw numbers are used only in memory; shortened fields are never
normalized in the authoritative source row.
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from oss_research.sources.army_bulk import ARMY_BULK_SHA256, IndexedRow, _verified_scan, conflict_triage


def plan(db: sqlite3.Connection, first: int, last: int, include_short: bool):
    if first < 1 or last < first or last - first >= 25:
        raise ValueError("Use a valid range of one to 25 PDF pages.")
    source_rows = db.execute("""
        SELECT l.person_id, s.source_record_id, s.source_page, s.source_row_number,
               s.last_name, s.first_name, s.middle_name_or_initial, s.serial_number_normalized
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        ORDER BY s.source_page, s.source_row_number, l.person_id
    """)
    members = defaultdict(list)
    for pid, rid, page, row, surname, given, middle, raw in source_rows:
        field = (raw or "").strip()
        if re.fullmatch(r"[0-9]{8}", field):
            basis = "exact_eight_digit"
        elif include_short and re.fullmatch(r"[0-9]{7}", field):
            basis = "seven_digit_zero_padded_lead"
        else:
            continue
        members[field.zfill(8).encode("ascii")].append((pid, rid, page, row, surname, given, middle, basis))
    indexed, review_rows = defaultdict(list), {}
    for field, group in members.items():
        shared = len({member[0] for member in group}) > 1
        for pid, rid, page, row, surname, given, middle, basis in group:
            if first <= page <= last:
                indexed[field].append(IndexedRow(pid, rid, page, row, surname or "", given or "", middle or "",
                                                  field, shared))
                review_rows[rid, pid] = dict(page=page, row=row, source_record_id=rid,
                                             person_id=pid, comparison_basis=basis,
                                             shared_identifier=shared, matches=[])
    return dict(indexed), review_rows


def compare(db: sqlite3.Connection, path: Path, first: int, last: int, include_short: bool, include_context: bool = False):
    indexed, rows = plan(db, first, last, include_short)
    found, count, digest, _ = _verified_scan(path, indexed, ARMY_BULK_SHA256)
    for item in found:
        row = rows[item.source_record_id, item.person_id]
        seen = dict(
            record_ordinal=item.ordinal, name_alignment=item.alignment,
            name_conflict_class=conflict_triage(item.indexed_name, item.army_name, item.alignment),
            army_entry_date_code=item.entry_date_code, army_grade_code=item.grade_code,
            civilian_occupation_code=item.occupation_code,
        )
        if include_context:
            seen["private_card_context"] = dict(
                layout=item.card_layout, nativity_code=item.nativity_code, birth_year_code=item.birth_year_code,
            )
        row["matches"].append(seen)
    ordered = sorted(rows.values(), key=lambda r: (r["page"], r["row"], r["person_id"]))
    summary = Counter()
    for row in ordered:
        basis = row["comparison_basis"]
        summary[basis + "_rows"] += 1
        if row["matches"]:
            summary[basis + "_rows_with_hits"] += 1
    return dict(mode="comparison_only", source_records_scanned=count, payload_sha256=digest,
                counters=dict(sorted(summary.items())), rows=ordered)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--file", type=Path, required=True, help="Pinned NARA Army ZIP or DAT")
    parser.add_argument("--page", type=int, required=True)
    parser.add_argument("--through-page", type=int)
    parser.add_argument("--include-short", action="store_true",
                        help="Include comparison-only, leading-zero leads for exactly seven digits")
    parser.add_argument("--include-context", action="store_true",
                        help="Private diagnostics only: include layout-aware nativity and birth-year codes")
    args = parser.parse_args()
    with sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        report = compare(db, args.file, args.page, args.through_page or args.page, args.include_short, args.include_context)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
