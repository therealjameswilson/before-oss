"""Inventory the evidence behind negative protocol dispositions without reclassifying anyone.

An adapter result, a free-text note, and a source-inspection count are
checkpoints for a reviewer. None proves that all protocol steps were done.
Only IDs, printed locators, and derived flags appear in bounded case output.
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


AUDIT_SQL = f"""
    WITH scoped AS (
        SELECT p.person_id, p.commissioned_officer, p.difficulty_tier,
               p.archival_review_priority, p.personnel_file_reviewed,
               length(trim(coalesce(p.next_action,''))) > 0 AS has_next_action
        FROM person_entities p
        WHERE p.research_status = 'no_reliable_result_after_protocol'
          AND (:commissioned = 0 OR p.commissioned_officer = 1)
          AND NOT EXISTS (
              SELECT 1 FROM entity_supersessions e
              WHERE e.superseded_person_id=p.person_id
          )
    ), log_flags AS (
        SELECT a.person_id, count(*) AS attempted_records,
               sum(a.sources_reviewed > 0 AND a.outcome NOT IN ('blocked','error'))
                   AS inspection_records,
               max(length(trim(coalesce(a.rejection_reasons,''))) > 0
                   AND a.outcome NOT IN ('blocked','error')) AS has_rejection_note,
               max(a.outcome IN ('blocked','error')) AS has_access_failure,
               max(a.source_adapter = 'cia' AND a.completed_at IS NOT NULL
                   AND a.outcome IN ('no_result','candidate_found','source_reviewed','candidate_rejected'))
                   AS has_cia_adapter_result,
               max(a.source_adapter = 'nara' AND a.completed_at IS NOT NULL
                   AND a.outcome IN ('no_result','candidate_found','source_reviewed','candidate_rejected'))
                   AS has_nara_adapter_result,
               max(a.source_adapter = 'loc' AND a.completed_at IS NOT NULL
                   AND a.outcome IN ('no_result','candidate_found','source_reviewed','candidate_rejected'))
                   AS has_loc_adapter_result
        FROM research_attempts a JOIN scoped s USING (person_id)
        WHERE {NONPLANNED_ATTEMPT_SQL}
        GROUP BY a.person_id
    ), ranked_locators AS (
        SELECT l.person_id, r.source_page, r.source_row_number, r.box_number,
          row_number() OVER (PARTITION BY l.person_id ORDER BY
                             r.source_page, r.source_row_number, r.source_record_id) AS pos
        FROM scoped p JOIN person_source_links l USING (person_id)
        JOIN source_records r USING (source_record_id)
    )
    SELECT p.person_id, p.commissioned_officer, p.difficulty_tier,
           p.archival_review_priority, p.personnel_file_reviewed,
           p.has_next_action, r.source_page, r.source_row_number, r.box_number,
           coalesce(a.attempted_records,0) AS attempted_records,
           coalesce(a.inspection_records,0) AS inspection_records,
           coalesce(a.has_rejection_note,0) AS has_rejection_note,
           coalesce(a.has_access_failure,0) AS has_access_failure,
           coalesce(a.has_cia_adapter_result,0) AS has_cia_adapter_result,
           coalesce(a.has_nara_adapter_result,0) AS has_nara_adapter_result,
           coalesce(a.has_loc_adapter_result,0) AS has_loc_adapter_result
    FROM scoped p LEFT JOIN ranked_locators r ON r.person_id=p.person_id AND r.pos=1
    LEFT JOIN log_flags a ON a.person_id=p.person_id
    WHERE :single_attempt = 0 OR coalesce(a.attempted_records,0) = 1
    ORDER BY (coalesce(a.inspection_records,0) = 0) DESC,
             coalesce(a.has_rejection_note,0), p.has_next_action,
             p.archival_review_priority = 'unassessed' DESC,
             coalesce(a.has_access_failure,0) DESC,
             r.source_page IS NULL, r.source_page, r.source_row_number, p.person_id
"""


def audit_dispositions(db, *, limit=25, commissioned=False, single_attempt=False):
    if not 0 <= limit <= 500:
        raise ValueError("Limit must be 0–500.")
    cursor = db.execute(AUDIT_SQL, {"commissioned": int(commissioned), "single_attempt": int(single_attempt)})
    fields = [column[0] for column in cursor.description]
    records = [dict(zip(fields, record, strict=True)) for record in cursor]
    counts = {
        "people_with_inspection": sum(p["inspection_records"] > 0 for p in records),
        "people_with_one_attempt": sum(p["attempted_records"] == 1 for p in records),
        "people_with_rejection_note": sum(p["has_rejection_note"] for p in records),
        "people_without_rejection_note": sum(not p["has_rejection_note"] for p in records),
        "people_with_access_failure": sum(p["has_access_failure"] for p in records),
        "people_with_cia_adapter_result": sum(p["has_cia_adapter_result"] for p in records),
        "people_with_nara_adapter_result": sum(p["has_nara_adapter_result"] for p in records),
        "people_with_loc_adapter_result": sum(p["has_loc_adapter_result"] for p in records),
        "people_with_archival_assessment": sum(
            p["archival_review_priority"] != "unassessed" or p["personnel_file_reviewed"]
            for p in records
        ),
        "people_with_next_action": sum(p["has_next_action"] for p in records),
        "people_with_reviewed_original": sum(p["personnel_file_reviewed"] for p in records),
        "commissioned": sum(p["commissioned_officer"] == 1 for p in records),
        "not_commissioned": sum(p["commissioned_officer"] == 0 for p in records),
        "commissioned_indeterminate": sum(p["commissioned_officer"] is None for p in records),
    }
    return {
        "selection_version": "negative-protocol-log-audit-v1",
        "scope": "commissioned_officers" if commissioned else "all_personnel",
        **({"attempt_filter": "one_nonplanned_log_record"} if single_attempt else {}),
        "people_matching": len(records),
        "log_indicators_not_completion": counts,
        "people": records[:limit],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True, help="Read-only SQLite checkpoint")
    parser.add_argument("--limit", type=int, default=25, help="0 summarizes counts only")
    parser.add_argument("--commissioned", action="store_true", help="Restrict to known commissioned flags")
    parser.add_argument("--single-attempt", action="store_true",
                        help="Select one nonplanned attempt record for manual review, not a verdict on protocol")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        print(json.dumps(audit_dispositions(db, limit=args.limit, commissioned=args.commissioned,
                                            single_attempt=args.single_attempt),
                         ensure_ascii=False, indent=2))
