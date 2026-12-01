"""Count same-name Army entries for one printed index page, without emitting identifiers.

Discovery only: disambiguates an exact identifier lead but does not update
SQLite, decide identities, or equate absence from the Army file with no service.
"""

import argparse
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

from oss_research.sources.army_bulk import (
    ARMY_BULK_ARCHIVE_SHA256, ARMY_BULK_BYTES, ARMY_BULK_MEMBER,
    ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_RECORD_LENGTH, _file_sha256, _tokens,
)

WORD = re.compile(rb"[A-Z0-9]+")


def literal_name_prefix(surname, given):
    """Return an exact census prefix, or None when the printed name is out of scope."""
    surname_tokens = _tokens(surname or "")
    given_tokens = _tokens(given or "")
    if not surname_tokens or len(given_tokens) != 1 or len(given_tokens[0]) < 2:
        return None  # Do not broaden missing, initial-only, or multi-word given names.
    return [part.encode("ascii") for part in surname_tokens + given_tokens]


def count_candidate_prefixes(rows, records):
    """Compare selected printed names in one scan; locators may span pages."""
    by_first_token = defaultdict(list)
    counts = {}
    for locator, surname, given, middle in rows:
        prefix = literal_name_prefix(surname, given)
        if prefix is None:
            continue
        if locator in counts:
            raise ValueError("The same printed locator was selected twice.")
        initial = _tokens(middle or "")
        initial = initial[0][0].encode("ascii") if initial and initial != ["NMI"] else None
        counts[locator] = Counter()
        by_first_token[prefix[0]].append((locator, prefix, initial))
    if not counts:
        raise ValueError("No eligible printed names in the requested selection.")
    digest = hashlib.sha256()
    total = 0
    for total, record in enumerate(records, 1):
        if len(record) != ARMY_RECORD_LENGTH or not record.endswith(b"\r\n"):
            raise ValueError(f"Unexpected Army record length at ordinal {total}")
        digest.update(record)
        block = record[8:32].strip().upper()
        first = WORD.match(block)
        if not first:
            continue
        candidates = by_first_token.get(first[0])
        if not candidates:
            continue
        name = WORD.findall(block)
        for locator, prefix, initial in candidates:
            if name[:len(prefix)] != prefix:
                continue
            extra = name[len(prefix):]
            category = ("middle_not_required" if initial is None else "middle_absent" if not extra
                        else "middle_agrees" if extra[0].startswith(initial) else "middle_differs")
            counts[locator][category] += 1
    return counts, total, digest.hexdigest()


def count_names(db, records, page):
    """Return per-row middle-initial counts and payload SHA-256 for one page."""
    return count_candidate_prefixes(db.execute(
        """SELECT source_row_number, last_name, first_name, middle_name_or_initial
           FROM source_records WHERE source_page=? ORDER BY source_row_number""", (page,)
    ), records)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--database", type=Path, required=True)
    ap.add_argument("--file", type=Path, required=True, help="Pinned official Army ZIP")
    ap.add_argument("--page", type=int, required=True)
    args = ap.parse_args()
    with args.file.open("rb") as handle, closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        if _file_sha256(handle) != ARMY_BULK_ARCHIVE_SHA256:
            raise ValueError("Army ZIP SHA-256 mismatch")
        with ZipFile(handle) as z:
            member = z.getinfo(ARMY_BULK_MEMBER)
            if member.file_size != ARMY_BULK_BYTES:
                raise ValueError("Unexpected Army member size")
            with z.open(member) as payload:
                counts, total, digest = count_names(db, payload, args.page)
    if digest != ARMY_BULK_SHA256 or total != ARMY_BULK_RECORDS:
        raise ValueError("Army payload verification failed")
    print(json.dumps({"source_page": args.page, "army_records_audited": total, "payload_sha256": digest,
                      "counts_by_printed_row": counts}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
