"""Create a private, candidate-only queue from three pre-OSS federal registers.

Join the published name index to the OSS roster. The name index is only a
locator. Review the original register entry and independent identity evidence
before creating a claim. No names, research flags or claims are changed here.
"""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import unicodedata

from oss_research.analytics import IDENTIFIED_EMPLOYER_SQL, VERIFIED_SQL


# Inclusive PDF image ranges of the separate named-persons index, verified
# against the introductions, final Z pages, and scans of blank tail pages.
BOOKS = {
    1940: ("b60aafe7b9d19492aa9ca910cdb47ff1", 253, 287),
    1941: ("0fcb2531e1f47cf0606f8ccd5dd29c03", 275, 312),
    1942: ("9b8a568f52be73c611fdc6f9e12b4648", 307, 345),
}
TITLE_PREFIX = re.compile(
    r"^(?:(?:brig\.?|maj\.?|lt\.?)\s*gen\.?|commander|cmdr\.?|"
    r"colonel|col\.?|major|maj\.?|captain|capt\.?|lieutenant|lt\.?|"
    r"ensign|ens\.?|chaplain|dr\.?|rev\.?|mrs\.?|miss|mr\.?)\s+",
    re.IGNORECASE,
)
LINE = re.compile(r"^\s*([\w'’ -]+),\s*(.+?)[\s._,'’*—–-]*(\d{1,3}(?:\s*,\s*\d{1,3})*)[\s.,;:'’*]*$")
CONTINUATION = re.compile(r"^\s*(\d{1,3}(?:\s*,\s*\d{1,3})+)\s*\.?\s*$")
SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "v"}


def tokens(value):
    text = unicodedata.normalize("NFKD", value.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return tuple(re.findall(r"[a-z]+", text.replace("'", "").replace("’", "")))


def keys(last, given):
    last_key = "".join(tokens(last))
    given = TITLE_PREFIX.sub("", given.strip())
    parts = list(tokens(given))
    suffix = parts.pop() if parts and parts[-1] in SUFFIXES else ""
    if not last_key or not parts or len(parts[0]) < 2:
        return ()
    return tuple(parts), (last_key, parts[0], tuple(part[0] for part in parts[1:]), suffix)


def index_entries(raw, max_reference):
    """Yield OCR spelling and printed references; never silently repair a name."""
    pending = None
    for line in raw.splitlines():
        match = LINE.fullmatch(line)
        continuation = CONTINUATION.fullmatch(line) if pending else None
        if continuation:
            refs = tuple(int(n) for n in re.findall(r"\d+", continuation[1]))
            if all(1 <= n <= max_reference for n in refs):
                pending = (*pending[:2], pending[2] + refs)
                continue
        if pending:
            yield pending
            pending = None
        if not match:
            continue
        last, given, printed = match.groups()
        refs = tuple(int(n) for n in re.findall(r"\d+", printed))
        if keys(last, given) and all(1 <= n <= max_reference for n in refs) and not re.search(r"\d", given):
            pending = (last.strip(), given.strip(" ._"), refs)
    if pending:
        yield pending


def roster(connection):
    matched = defaultdict(dict)
    verified = {pid for (pid,) in connection.execute(f"""
        SELECT DISTINCT a.person_id FROM affiliations a
        JOIN person_entities pe USING(person_id)
        WHERE {VERIFIED_SQL} AND ({IDENTIFIED_EMPLOYER_SQL})
    """)}
    rows = connection.execute(
        """
        SELECT p.person_id,p.display_name,p.identity_status,p.research_status,
          p.personnel_category,r.last_name,r.first_name,r.middle_name_or_initial,r.suffix,
          r.source_page,r.source_row_number
        FROM person_entities p
        JOIN person_source_links l ON l.person_id=p.person_id
        JOIN source_records r ON r.source_record_id=l.source_record_id
        LEFT JOIN entity_supersessions e ON e.superseded_person_id=p.person_id
        WHERE e.superseded_person_id IS NULL
        ORDER BY r.source_page,r.source_row_number
        """
    )
    eligible = scanned = 0
    for row in rows:
        scanned += 1
        given = " ".join(row[field] for field in ("first_name", "middle_name_or_initial", "suffix") if row[field])
        parsed = keys(row["last_name"], given)
        if not parsed:
            continue
        eligible += 1
        full, key = parsed
        matched[key].setdefault((row["person_id"], full),
                                dict(row, existing_employer=int(row["person_id"] in verified)))
    return matched, scanned, eligible


def scan(database, pdf_root):
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        matched, scanned, eligible = roster(conn)
    candidates = []
    manifest = {}
    for year, (package, first, last) in BOOKS.items():
        pdf = pdf_root / f"register-{year}.pdf"
        with pdf.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        raw = subprocess.run(
            ["pdftotext", "-f", str(first), "-l", str(last), "-raw", str(pdf), "-"],
            capture_output=True, check=True, text=True,
        ).stdout.split("\f")
        if raw[-1].strip() or len(raw) != last - first + 2 or "INDEX OF PERSONS LISTED" not in raw[0]:
            raise ValueError(f"{year}: index extraction did not yield the expected images")
        counts = Counter()
        url = f"https://www.govinfo.gov/content/pkg/GOVPUB-CS1-{package}/pdf/GOVPUB-CS1-{package}.pdf"
        for index_image, page in enumerate(raw[:-1], start=first):
            for surname, given, printed in index_entries(page, first - 17):
                counts["parsed_index_lines"] += 1
                full, key = keys(surname, given)
                for (person_id, oss_full), row in matched.get(key, {}).items():
                    # With multiple middle names, initialized matching is allowed
                    # only when at least one side really supplies an initial;
                    # a disagreeing expanded given name is not the same name.
                    if any(a != b and len(a) > 1 and len(b) > 1 for a, b in zip(full, oss_full)):
                        continue
                    counts["candidate_links"] += 1
                    candidates.append({
                        "register_year": year,
                        "register_ocr_name": f"{surname}, {given}",
                        "register_index_image": index_image,
                        "printed_references": ";".join(map(str, printed)),
                        "locator_url": f"{url}#page={index_image}",
                        "index_name_match": "exact_tokens" if full == oss_full else "compatible_middle_initial",
                        "oss_name_key_count": len({pid for pid, _ in matched[key]}),
                        **{k: row[k] for k in ("person_id", "display_name", "identity_status",
                             "research_status", "personnel_category", "source_page",
                             "source_row_number", "existing_employer")},
                    })
        manifest[year] = dict(counts, source=url, sha256=digest, bytes=pdf.stat().st_size,
                              first_index_image=first, last_index_image=last)
    if not candidates:
        raise ValueError("No candidate links; inspect extraction and input schema")
    return candidates, {
        "source_rows_screened": scanned,
        "source_rows_with_eligible_names": eligible,
        "unique_candidate_people": len({row["person_id"] for row in candidates}),
        "unique_candidate_people_without_verified_employer": len(
            {row["person_id"] for row in candidates if not row["existing_employer"]}),
        "candidate_links": len(candidates),
        "books": manifest,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database", "pdf-root", "private-queue", "report"):
        parser.add_argument("--" + option, required=True, type=Path)
    args = parser.parse_args()
    candidates, audit = scan(args.database, args.pdf_root)
    candidates.sort(key=lambda r: (
        r["existing_employer"], r["oss_name_key_count"], r["index_name_match"] != "exact_tokens",
        r["display_name"], -r["register_year"], r["register_index_image"],
    ))
    with args.private_queue.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(candidates[0]))
        writer.writeheader()
        writer.writerows(candidates)
    with args.report.open("x", encoding="utf-8") as stream:
        json.dump(audit, stream, indent=2)
        stream.write("\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
