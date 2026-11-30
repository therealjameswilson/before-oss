"""Count Army names for one index page without displaying protected fields."""

import argparse
from collections import defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, _tokens


WORDS = re.compile(rb"[A-Z0-9]+")
SUFFIXES = {b"JR", b"SR", b"II", b"III", b"IV", b"V"}


def as_tokens(value):
    return tuple(word.encode("ascii") for word in _tokens(value or ""))


def census(rows, records):
    by_initial_token = defaultdict(list)
    results = {row[0]: {} for row in rows}
    suffixes = {row[0]: {} for row in rows if row[4]}
    for row, last, first, middle, suffix in rows:
        prefix = as_tokens(last) + as_tokens(first)
        if as_tokens(last) and as_tokens(first):
            by_initial_token[prefix[0]].append((row, prefix, as_tokens(middle), as_tokens(suffix)))
    sha256 = hashlib.sha256()
    total = 0

    def count(target, row, assessment):
        target[row][assessment] = target[row].get(assessment, 0) + 1

    for record in records:
        total += 1
        if len(record) != 91 or not record.endswith(b"\r\n"):
            raise ValueError(f"Malformed fixed-width Army record at ordinal {total}.")
        sha256.update(record)
        raw_name = record[8:32].upper()
        first_token = WORDS.search(raw_name)
        candidates = by_initial_token.get(first_token.group()) if first_token else None
        if not candidates:
            continue
        name = tuple(WORDS.findall(raw_name))
        for row, prefix, middle, suffix in candidates:
            if name[:len(prefix)] != prefix:
                continue
            tail = name[len(prefix):]
            # A single trailing V is generally a middle initial. Treat it as
            # the Roman-numeral suffix only following a middle token, or when
            # the printed row itself supplies V as a suffix and no middle.
            actual_suffix = tail[-1:] if tail and tail[-1] in SUFFIXES and (
                tail[-1] != b"V" or len(tail) > 1 or (suffix == (b"V",) and not middle)
            ) else ()
            actual_middle = tail[:-1] if actual_suffix else tail
            if not middle or middle == (b"NMI",):
                status = "index_lacks_middle"
            elif not actual_middle or actual_middle == (b"NMI",):
                status = "middle_absent"
            else:
                status = "middle_agrees" if actual_middle[0][:1] == middle[0][:1] else "middle_differs"
            count(results, row, status)
            if suffix:
                count(suffixes, row, "suffix_agrees" if suffix == actual_suffix else
                      "suffix_differs" if actual_suffix else "suffix_absent")
                if status == "middle_agrees" and suffix == actual_suffix:
                    count(suffixes, row, "both_agree")
    return {"payload_sha256": sha256.hexdigest(), "army_records_audited": total,
            "counts_by_printed_row": results, "suffix_counts_by_printed_row": suffixes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--page", type=int, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute(
            """SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix
            FROM source_records WHERE source_page=? ORDER BY source_row_number""", (args.page,)
        ).fetchall()
    if not rows:
        parser.error("Page not found in the index database.")
    with ZipFile(args.archive) as archive, archive.open("ASNEF.FIN.DAT") as records:
        report = census(rows, records)
    if (report["payload_sha256"], report["army_records_audited"]) != (ARMY_BULK_SHA256, ARMY_BULK_RECORDS):
        parser.error("Army records do not match the pinned archive.")
    print(json.dumps(dict(report, source_page=args.page), indent=2))


if __name__ == "__main__":
    main()
