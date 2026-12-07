"""Flag published student claims depending on an Army codebook of uncertain applicability."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import date
import json
from pathlib import Path
import re
import sqlite3


ISO = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)")
MAY_1943 = date(1943, 5, 1)
JUNE_1943 = date(1943, 6, 1)


def date_disposition(texts):
    days = set()
    for text in texts:
        for value in ISO.findall(text or ""):
            try:
                days.add(date.fromisoformat(value))
            except ValueError:
                continue
    if not days:
        return "intake_date_not_found", None
    if len(days) != 1:
        return "multiple_dates_require_review", None
    observed, = days
    if observed < MAY_1943:
        return "before_may_1943_screening_cutoff", observed.isoformat()
    if observed < JUNE_1943:
        return "may_1943_screening_month", observed.isoformat()
    return "after_may_1943_screening_cutoff", observed.isoformat()


def audit(db):
    rows = db.execute("""
        SELECT a.affiliation_id,p.person_id,a.start_date,a.end_date,a.date_precision,
               c.claim_text,c.evidence_paraphrase,c.temporal_assessment
        FROM affiliations a
        JOIN claims c USING(affiliation_id)
        JOIN person_entities p ON p.person_id=a.person_id
        WHERE a.relationship_type='student'
          AND a.publication_status IN ('published','publish_qualified')
          AND c.publication_status IN ('published','publish_qualified')
          AND EXISTS (
            SELECT 1 FROM claim_sources cs JOIN sources s USING(source_id)
            WHERE cs.claim_id=c.claim_id AND s.title LIKE '%Compiled Code Lists%'
              AND (s.locator LIKE '%304%' OR cs.locator_override LIKE '%304%')
          )
        ORDER BY a.affiliation_id,c.claim_id
    """).fetchall()
    by_affiliation = {}
    for aid,pid,*texts in rows:
        by_affiliation.setdefault(aid,(pid,[]))[1].extend(texts)
    # Use item-level Army record context, not a codebook's publication date
    # or the project access date. Conflicting dates are routed to manual review.
    army_locators = db.execute("""
        SELECT c.affiliation_id,cs.locator_override
        FROM claim_sources cs
        JOIN claims c USING(claim_id)
        JOIN sources s USING(source_id)
        WHERE c.publication_status IN ('published','publish_qualified')
          AND (s.title LIKE '%Electronic Army Serial Number Merged File%'
               OR s.title LIKE '%Army Enlistment Records%')
    """).fetchall()
    for aid,locator in army_locators:
        if aid in by_affiliation:
            by_affiliation[aid][1].append(locator)
    flags = []
    for aid,(pid,texts) in by_affiliation.items():
        disposition, observed = date_disposition(texts)
        flags.append(dict(affiliation_id=aid,person_id=pid,disposition=disposition,observed_card_date=observed))
    return {
        "scope": "published student affiliations linked to the compiled code lists and physical page 304",
        "dispositions": dict(sorted(Counter(r["disposition"] for r in flags).items())),
        "affiliations_checked": len(flags),
        "people_represented": len({r["person_id"] for r in flags}),
        "flags": [r for r in flags if r["disposition"]!="after_may_1943_screening_cutoff"],
        "interpretation": "May 1943 is a provisional screening cutoff, not the verified effective date of code 992. Later dates are not validated. Review flags do not automatically retract claims.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--include-review-ids", action="store_true", help="Include private-review queue IDs, not personal data.")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        report = audit(db)
    if not args.include_review_ids:
        report.pop("flags")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
