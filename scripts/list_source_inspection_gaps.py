"""Select a bounded, reproducible second-pass batch without changing dispositions.

An inspection gap means that a real attempt exists but none of those attempts
records a positive source-inspection count. This is a log audit, not proof that
no source was consulted and never grounds for a bulk rejection or status change.
"""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from oss_research.research_coverage import NONPLANNED_ATTEMPT_SQL

GAPS_SQL = f"""
    WITH attempt_depth AS (
        SELECT person_id, COUNT(*) AS attempts,
               MAX(CASE WHEN sources_reviewed > 0 THEN 1 ELSE 0 END) AS inspected
        FROM research_attempts
        WHERE {NONPLANNED_ATTEMPT_SQL}
        GROUP BY person_id
    ), eligible AS (
        SELECT p.person_id, p.display_name, p.research_status, p.difficulty_tier, a.attempts
        FROM person_entities p JOIN attempt_depth a USING (person_id)
        WHERE a.inspected = 0
          AND (:officers_only = 0 OR p.commissioned_officer = 1)
          AND NOT EXISTS (
              SELECT 1 FROM entity_supersessions e WHERE e.superseded_person_id = p.person_id
          )
    ), originals AS (
        SELECT e.*, s.source_page AS page, s.source_row_number AS row_in_page, s.box_number AS box,
               ROW_NUMBER() OVER (
                   PARTITION BY e.person_id ORDER BY s.source_page, s.source_row_number, s.source_record_id
               ) AS original_order
        FROM eligible e JOIN person_source_links l USING (person_id)
        JOIN source_records s USING (source_record_id)
        WHERE :page IS NULL OR s.source_page = :page
    )
"""


def select_gaps(db, *, limit=25, page=None, officers_only=False):
    if not 0 <= limit <= 500 or (page is not None and page < 1):
        raise ValueError("Limit must be 0–500 and PDF pages start at 1.")
    params = dict(limit=limit, page=page, officers_only=int(officers_only))
    counts = dict(db.execute(GAPS_SQL + """
        SELECT research_status, count(*) FROM originals
        WHERE original_order = 1 GROUP BY research_status ORDER BY research_status
    """, params))
    cursor = db.execute(GAPS_SQL + """
        SELECT person_id, display_name, research_status, difficulty_tier, attempts, page, row_in_page, box
        FROM originals WHERE original_order = 1
        ORDER BY CASE research_status
          WHEN 'no_reliable_result_after_protocol' THEN 0
          WHEN 'conflicting_sources' THEN 1
          WHEN 'candidate_found' THEN 2
          WHEN 'in_progress' THEN 3
          ELSE 4
        END, page, row_in_page, person_id
        LIMIT :limit
    """, params)
    keys = [column[0] for column in cursor.description]
    return {
        "selection_version": "active-attempted-no-recorded-inspection-v1",
        "people_matching": sum(counts.values()),
        "statuses": counts,
        "people": [dict(zip(keys, row, strict=True)) for row in cursor],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=25, help="0 summarizes counts only")
    parser.add_argument("--page", type=int, help="Filter by a linked printed PDF page")
    parser.add_argument("--commissioned", action="store_true", help="Restrict to confirmed commissioned flags")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        print(json.dumps(select_gaps(db, limit=args.limit, page=args.page,
                                    officers_only=args.commissioned), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
