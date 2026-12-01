"""Inspect bounded historical context for literal Army-name matches, without serials."""
from __future__ import annotations

import argparse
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


def inspect_context(records, surname: str, given: str, max_matches: int):
    """Require full surname and given-name tokens; a hit alone is not identification."""
    left, right = as_tokens(surname), as_tokens(given)
    if not left or not right or max_matches < 1:
        raise ValueError("A complete name and a positive match bound are required.")
    prefix = left + right
    digest = hashlib.sha256()
    total = 0
    matches = []
    for row in records:
        total += 1
        if len(row) != ARMY_RECORD_LENGTH or not row.endswith(b"\r\n"):
            raise ValueError(f"Malformed Army record at ordinal {total}.")
        digest.update(row)
        # The first byte check avoids normalizing millions of nonmatching names.
        candidate = row[8:32].lstrip().upper()
        if not candidate.startswith(left[0][:1]):
            continue
        tokens = as_tokens(candidate.decode("ascii", "replace"))
        if tokens[:len(prefix)] != prefix:
            continue
        if len(matches) == max_matches:
            raise ValueError("Too many literal names; refine the lookup before inspecting individual records.")
        layout, _, birth, occupation = _card_context(row)
        matches.append(dict(
            name=" ".join(x.decode("ascii") for x in tokens),
            entry_date_code=_field(row,41,47), grade=_field(row,47,51),
            occupation_code=occupation, layout=layout, birth=birth,
            has_eight_digit_field=row[:8].isdigit(),
        ))
    return dict(payload_sha256=digest.hexdigest(),army_records_audited=total,matches=matches)


def main() -> None:
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","archive"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("page","row"):
        cli.add_argument("--"+flag,type=int,required=True)
    cli.add_argument("--max-matches",type=int,default=5)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        name=db.execute("""SELECT last_name,first_name FROM source_records
                           WHERE source_page=? AND source_row_number=?""",(args.page,args.row)).fetchall()
    if len(name)!=1 or not all(name[0]):
        cli.error("Select one printed row with complete given and family names.")
    try:
        with ZipFile(args.archive) as archive, archive.open(ARMY_BULK_MEMBER) as records:
            report=inspect_context(records,*name[0],args.max_matches)
        if (report["payload_sha256"],report["army_records_audited"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
            raise ValueError("The input does not match the pinned official Army archive.")
    except (ValueError, KeyError) as error:
        cli.error(str(error))
    print(json.dumps(report))


if __name__=="__main__":
    main()
