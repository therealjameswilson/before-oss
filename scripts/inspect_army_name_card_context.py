"""Inspect bounded historical context for literal Army-name matches, without serials."""
from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER,
    ARMY_BULK_RECORDS,
    ARMY_BULK_SHA256,
    ARMY_RECORD_LENGTH,
    _card_context,
    _field,
)
from scripts.census_reviewed_army_names import as_tokens


def inspect_context(records, surname: str, given: str, max_matches: int, *, residence_codes=False):
    """Require full surname and given-name tokens; a hit alone is not identification."""
    report = inspect_group_contexts(records, {1: (surname, given)}, max_matches,
                                    residence_codes=residence_codes)
    return dict(payload_sha256=report["payload_sha256"], army_records_audited=report["army_records_audited"],
                matches=report["matches_by_printed_row"][1])


def inspect_group_contexts(records, names: dict[int, tuple[str, str]], max_matches: int, *,
                           residence_codes=False):
    """One verified pass for a bounded selection, preserving colliding name prefixes."""
    if not 1 <= len(names) <= 25 or max_matches < 1:
        raise ValueError("Select one to 25 names and a positive per-row match bound.")
    by_initial = defaultdict(lambda: defaultdict(list))
    for printed_row, (surname, given) in names.items():
        left, right = as_tokens(surname), as_tokens(given)
        if not left or not right or printed_row < 1:
            raise ValueError("A positive printed row and complete name are required.")
        by_initial[left[0][:1]][left + right].append(printed_row)
    digest = hashlib.sha256()
    total = 0
    matches = {row: [] for row in names}
    for row in records:
        total += 1
        if len(row) != ARMY_RECORD_LENGTH or not row.endswith(b"\r\n"):
            raise ValueError(f"Malformed Army record at ordinal {total}.")
        digest.update(row)
        # The first byte check avoids normalizing millions of nonmatching names.
        candidate = row[8:32].lstrip().upper()
        group = by_initial.get(candidate[:1])
        if group is None:
            continue
        tokens = as_tokens(candidate.decode("ascii", "replace"))
        for prefix, printed_rows in group.items():
            if tokens[:len(prefix)] != prefix:
                continue
            layout, _, birth, occupation = _card_context(row)
            for printed in printed_rows:
                if len(matches[printed]) == max_matches:
                    raise ValueError(f"Too many literal names at printed row {printed}; refine the lookup.")
                entry = dict(
                    name=" ".join(x.decode("ascii") for x in tokens),
                    entry_date_code=_field(row,41,47), grade=_field(row,47,51),
                    occupation_code=occupation, layout=layout, birth=birth,
                    has_eight_digit_field=row[:8].isdigit(),
                )
                if residence_codes:
                    # Enlistment layout, columns 33–37 (1-based).
                    # Coarse codes only; no street address or service identifier.
                    entry["residence_codes"] = (
                        [_field(row,32,34), _field(row,34,37)] if layout=="enlistment" else None
                    )
                matches[printed].append(entry)
    return dict(payload_sha256=digest.hexdigest(),army_records_audited=total,matches_by_printed_row=matches)


def main() -> None:
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","archive"):
        cli.add_argument("--"+flag,type=Path,required=True)
    cli.add_argument("--page",type=int,required=True)
    cli.add_argument("--row",type=int,action="append",required=True,
                     help="Printed row number; repeat to inspect up to 25 rows in one pass")
    cli.add_argument("--max-matches",type=int,default=5)
    cli.add_argument("--residence-codes",action="store_true",
                     help="Include state and county codes for enlistment-format matches")
    args=cli.parse_args()
    if not 1 <= len(args.row) <= 25 or len(args.row)!=len(set(args.row)) or min(args.row) < 1:
        cli.error("Specify one to 25 distinct positive printed rows.")
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        marks = ",".join("?" for _ in args.row)
        rows = db.execute(f"""SELECT source_row_number,last_name,first_name FROM source_records
                              WHERE source_page=? AND source_row_number IN ({marks})""",(args.page,*args.row)).fetchall()
    names = {r: (surname, given) for r, surname, given in rows}
    if len(rows)!=len(names) or set(names)!=set(args.row) or not all(all(n) for n in names.values()):
        cli.error("Select only printed rows with complete given and family names.")
    try:
        with ZipFile(args.archive) as archive, archive.open(ARMY_BULK_MEMBER) as records:
            if len(args.row)==1:
                report=inspect_context(records,*names[args.row[0]],args.max_matches,
                                       residence_codes=args.residence_codes)
            else:
                report=inspect_group_contexts(records,names,args.max_matches,
                                              residence_codes=args.residence_codes)
        if (report["payload_sha256"],report["army_records_audited"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
            raise ValueError("The input does not match the pinned official Army archive.")
    except (ValueError, KeyError) as error:
        cli.error(str(error))
    print(json.dumps(report))


if __name__=="__main__":
    main()
