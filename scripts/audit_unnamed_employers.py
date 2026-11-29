"""One-off, read-only audit of the employer descriptions reviewed in Batch 1070."""
from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from oss_research.analytics import VERIFIED_SQL

# These are adjudicated source descriptions, not a general name-classification
# heuristic. An unreviewed description is not reclassified by this audit.
UNNAMED_DESCRIPTIONS = frozenset({
    "Unnamed New York anti-Fascist newspaper",
    "a New York law firm",
    "a Philadelphia advertising firm",
    "a Winston-Salem cotton mill",
    "a chemical plant (not named)",
    "a friend's office in Lisbon (organization not named)",
    "a guarantee and trust company in New York",
    "a private company in Chile",
    "a private school near Cornell",
    "a technical school",
    "an advertising firm in Montreal",
    "an unnamed factory",
    "employer not named",
    "high school in Patton",
    "his father's flower business",
    "his uncles' timber business",
    "local high school",
    "plumbing concern in New York",
    "three different Chinese factories",
    "unnamed Los Angeles dental practice",
    "unnamed employer",
    "unnamed rayon mill",
})


def audit(connection):
    current, adjusted = set(), set()
    excluded = 0
    for person_id, relationship, organization_id, label in connection.execute(
        f"""
        SELECT pe.person_id, a.relationship_type, a.organization_id, a.organization_name_as_found
        FROM affiliations a JOIN person_entities pe USING (person_id)
        WHERE {VERIFIED_SQL}
            AND a.relationship_type IN ('employment', 'self_employment')
            AND NOT EXISTS (
                SELECT 1 FROM entity_supersessions es WHERE es.superseded_person_id = pe.person_id
            )
        """
    ):
        if relationship != "self_employment" and not (organization_id or (label or "").strip()):
            continue
        current.add(person_id)
        if relationship == "employment" and not organization_id and label in UNNAMED_DESCRIPTIONS:
            excluded += 1
        else:
            adjusted.add(person_id)
    return {
        "existing_metric_people": len(current),
        "reviewed_unnamed_affiliations": excluded,
        "people_without_another_counted_employer": len(current - adjusted),
        "people_after_this_targeted_correction": len(adjusted),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("research/research.sqlite"))
    args = parser.parse_args()
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as connection:
        print(json.dumps(audit(connection), indent=2))


if __name__ == "__main__":
    main()
