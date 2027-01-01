"""Build a private, unsent pull queue from independently checked OSS file locators."""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
import hashlib
import json
from pathlib import Path
import sqlite3


PRIORITY = {"critical": 0, "high": 1, "medium": 2, "low": 3}
FIELDS = (
    "archive_location", "box", "indexed_name", "source_page", "source_row_number",
    "source_record_id", "person_id", "catalog_naid", "catalog_description_url", "priority",
)
QUERY = """
    SELECT s.archive_location, s.box_number AS box, s.display_name AS indexed_name,
           s.source_page, s.source_row_number, s.source_record_id, p.person_id,
           r.naid AS catalog_naid, 'https://catalog.archives.gov/id/' || r.naid AS catalog_description_url,
           p.archival_review_priority AS priority
    FROM archival_catalog_file_locator_reviews r
    JOIN person_entities p ON p.person_id=r.person_id
    JOIN source_records s ON s.source_record_id=r.source_record_id
    JOIN person_source_links l ON l.source_record_id=r.source_record_id AND l.person_id=r.person_id
    WHERE r.series_naid=1593270
      AND p.personnel_file_reviewed=0 AND p.research_status='requires_archival_review'
      AND p.archival_review_priority IN ('critical','high','medium','low')
      AND p.nara_catalog_id=CAST(r.naid AS TEXT)
      AND r.naid NOT IN (1263923,1593270)
      AND length(trim(s.archive_location))>0 AND s.box_number>0
      AND NOT EXISTS (SELECT 1 FROM entity_supersessions e WHERE e.superseded_person_id=p.person_id)
    ORDER BY s.archive_location, s.box_number, s.source_page, s.source_row_number
"""


def plan(db, max_files):
    if not 1 <= max_files <= 500:
        raise ValueError("Select a positive archival batch limit of at most 500 files")
    rows = [dict(row) for row in db.execute(QUERY)]
    if len({r["person_id"] for r in rows}) != len(rows) or len({r["catalog_naid"] for r in rows}) != len(rows):
        raise ValueError("Duplicate person or catalog identifier in validated pull queue")
    groups = defaultdict(list)
    for row in rows:
        if row["priority"] == "critical":
            groups[(row["archive_location"], row["box"])].append(row)
    first = []
    for key in sorted(groups, key=lambda k: (-len(groups[k]), k)):
        group = groups[key]
        if len(first) + len(group) > max_files:
            # Maintain the documented priority order and never split a group.
            break
        first.extend(group)
    return rows, first


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--max-files", type=int, default=50)
    args = parser.parse_args()
    database = args.database.resolve()
    if not database.is_file() or any(Path(str(database) + s).exists() for s in ("-wal", "-journal")):
        parser.error("Use a closed, checkpointed SQLite database")
    directory = args.directory.resolve()
    if not directory.is_dir() or any(directory.iterdir()):
        parser.error("Provide an existing empty private directory")
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        db.row_factory = sqlite3.Row
        rows, first = plan(db, args.max_files)
    full_path = directory / "verified_locator_queue.csv"
    first_path = directory / "first_critical_pull.csv"
    write_csv(full_path, rows)
    write_csv(first_path, first)
    result = {
        "checkpoint_sha256": sha256(database),
        "scope": "Unreviewed files for primary archival-review profiles; independently verified current individual OSS Catalog locator and printed box required.",
        "queued_people": len(rows),
        "counts_by_priority": dict(Counter(r["priority"] for r in rows)),
        "queue_box_locations": len({(r["archive_location"], r["box"]) for r in rows}),
        "first_batch_people": len(first),
        "first_batch_box_locations": len({(r["archive_location"], r["box"]) for r in first}),
        "first_batch_max_files": args.max_files,
        "queue_sha256": sha256(full_path),
        "first_batch_sha256": sha256(first_path),
        "external_requests_sent": 0,
    }
    manifest = json.dumps(result, indent=2, sort_keys=True) + "\n"
    with (directory / "manifest.json").open("x", encoding="utf-8") as stream:
        stream.write(manifest)
    print(manifest, end="")


if __name__ == "__main__":
    main()
