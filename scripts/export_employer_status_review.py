"""Find review labels that are not supported by the current employer policy."""
import argparse
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.analytics import IDENTIFIED_EMPLOYER_SQL, VERIFIED_SQL


def mismatches(db):
    """Match analytics eligibility without modifying any research outcomes."""
    return db.execute(f"""
        SELECT pe.person_id, pe.display_name, pe.archive_location, pe.archive_box,
               pe.identity_status, CASE
                 WHEN pe.identity_status NOT IN ('confirmed','high_confidence')
                   THEN 'identity_not_verified'
                 WHEN MAX(CASE WHEN {IDENTIFIED_EMPLOYER_SQL} THEN 1 ELSE 0 END)
                   THEN 'named_evidence_below_policy'
                 WHEN MAX(CASE WHEN ({VERIFIED_SQL})
                              AND a.relationship_type='employment' THEN 1 ELSE 0 END)
                   THEN 'verified_unnamed_employment'
                 ELSE 'no_named_employer_affiliation'
               END AS reason
        FROM person_entities pe LEFT JOIN affiliations a USING(person_id)
        WHERE pe.research_status='verified_employer_found'
        AND NOT EXISTS (SELECT 1 FROM entity_supersessions es
                        WHERE es.superseded_person_id=pe.person_id)
        GROUP BY pe.person_id
        HAVING NOT MAX(CASE WHEN ({VERIFIED_SQL}) AND ({IDENTIFIED_EMPLOYER_SQL})
                            THEN 1 ELSE 0 END)
        ORDER BY pe.archive_location, CAST(pe.archive_box AS INTEGER), pe.display_name, pe.person_id
    """).fetchall()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", required=True, type=Path)
    p.add_argument("--output", type=Path, help="Optional new private CSV. No existing file is overwritten.")
    args = p.parse_args()
    path = args.database.resolve()
    if not path.is_file() or any(Path(f"{path}{suffix}").exists() for suffix in ("-wal", "-journal")):
        p.error("Pass a closed, checkpointed SQLite database file.")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        rows = mismatches(db)
    if args.output:
        with args.output.open("x", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(("person_id","indexed_display_name","archive_location","archive_box",
                             "identity_status","review_reason"))
            writer.writerows(rows)
    print(json.dumps({"profiles_for_review": len(rows), "reasons": Counter(row[-1] for row in rows)},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
