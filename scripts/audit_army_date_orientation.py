"""Find published Army-linked facts that may have transposed day and month.

This is triage, not a correction: two records for one person can have two real
dates. Inspect the pinned binary record and each claim before changing anything.
"""

import argparse
import calendar
from collections import defaultdict
from contextlib import closing
from datetime import date
import json
from pathlib import Path
import re

from oss_research.sources.army_bulk import historical_entry_date_for_review
from scripts.replay_documentary_cohort import open_ro


CLAIM_FIELDS = ("claim_text", "evidence_paraphrase", "temporal_assessment")
AFFILIATION_FIELDS = ("start_date", "end_date", "date_precision", "research_notes")
SOURCE_FIELDS = ("publication_record_date", "locator", "locator_override", "excerpt_override")
VISIBLE = ("published", "publish_qualified")


OSS_START = "1942-06-13"


def timestamp_description(day, layout):
    label = "Army Reserve Corps entry" if layout == "enlisted_reserve_corps" else "Army entry"
    early = day < OSS_START
    text = f"{label} recorded this category on {day}. "
    text += ("This observation predates the formal OSS. " if early else "Its relation to the person's first OSS duty is not established. ")
    return label, "documented_prewar" if early else "temporal_relation_uncertain", text+"The category does not date the work itself or name its employer."


def reversed_candidate(code):
    """Return genuinely different, valid dates under the two interpretations."""
    canonical = historical_entry_date_for_review(code)
    if canonical is None:
        return None
    day = date.fromisoformat(canonical)
    if day.day == day.month or day.day > 12:
        return None
    return canonical, date(day.year, day.day, day.month).isoformat()


def date_pattern(iso):
    value = date.fromisoformat(iso)
    month = calendar.month_name[value.month]
    label = f"(?:{month}|{month[:3]}\\.?)" if month != month[:3] else month
    suffix = "(?:st|nd|rd|th)?"
    space = r"\s+"
    join = r"(?:,\s*|\s+)"
    formats = [re.escape(iso), f"{label}{space}0?{value.day}{suffix}{join}{value.year}",
               f"0?{value.day}{suffix}{space}{label}{join}{value.year}"]
    # Slash dates are unconstrained (month-first and day-first both occur in
    # sources). Avoid a match unless an independent, explicit date agreed.
    return re.compile(r"(?<![\w/-])(?:"+"|".join(formats)+r")(?![\w/-])", re.IGNORECASE)


def audit(db):
    people = defaultdict(set)
    scanned = 0
    for r in db.execute("""SELECT p.person_id,p.display_name,s.source_page,s.source_row_number,
            json_extract(c.evidence_json,'$.army_entry_date_code') AS date_code,
            json_extract(c.evidence_json,'$.bulk_record_ordinal') AS ordinal
        FROM candidate_matches c JOIN person_entities p USING(person_id)
        JOIN source_records s ON s.source_record_id=json_extract(c.evidence_json,'$.source_record_id')
        JOIN person_source_links l ON l.person_id=p.person_id AND l.source_record_id=s.source_record_id
        WHERE c.candidate_url='https://catalog.archives.gov/id/1263923'
          AND c.match_assessment IN ('accepted','unreviewed','probable','plausible')
          AND json_extract(c.evidence_json,'$.name_alignment')='name_agrees'
          AND p.identity_status IN ('confirmed','high_confidence')
          AND NOT EXISTS(SELECT 1 FROM entity_supersessions e WHERE e.superseded_person_id=p.person_id)
        ORDER BY p.person_id,s.source_page,s.source_row_number,ordinal"""):
        if not r["date_code"] or not r["ordinal"]:
            continue
        scanned += 1
        dates = reversed_candidate(r["date_code"])
        if dates:
            people[r["person_id"]].add((r["display_name"], r["source_page"], r["source_row_number"], r["ordinal"], *dates))

    claims = defaultdict(dict)
    for row in db.execute("""SELECT c.person_id,c.claim_id,c.affiliation_id,c.claim_type,
                 c.claim_text,c.evidence_paraphrase,c.temporal_assessment,
                 a.start_date,a.end_date,a.date_precision,a.research_notes,
                 s.source_id,s.publication_record_date,s.locator,cs.locator_override,cs.excerpt_override
          FROM claims c JOIN claim_sources cs USING(claim_id) JOIN sources s USING(source_id)
          LEFT JOIN affiliations a USING(affiliation_id)
          WHERE c.publication_status IN ('published','publish_qualified')
            AND (a.affiliation_id IS NULL OR a.publication_status IN ('published','publish_qualified'))
            AND (s.stable_url='https://catalog.archives.gov/id/1263923'
                 OR s.stable_url LIKE 'https://catalog.archives.gov/id/1263923#%'
                 OR s.archival_identifier='NAID 1263923')
            AND cs.support_type='supports'"""):
        claims[row["person_id"]][(row["claim_id"],row["source_id"])] = row

    out = []
    for person_id, candidates in sorted(people.items()):
        if person_id not in claims:
            continue
        for name, page, line, ordinal, canonical, reverse in sorted(candidates):
            reversed_re, original_re = date_pattern(reverse), date_pattern(canonical)
            implicated = defaultdict(list)
            for (claim_id, source_id), row in claims[person_id].items():
                matched = [name for name in CLAIM_FIELDS+AFFILIATION_FIELDS+SOURCE_FIELDS
                           if reversed_re.search(row[name] or "")]
                if not matched:
                    continue
                original = [name for name in CLAIM_FIELDS+AFFILIATION_FIELDS+SOURCE_FIELDS
                            if original_re.search(row[name] or "")]
                implicated[claim_id].append(dict(source_id=source_id, affiliation_id=row["affiliation_id"],
                    claim_type=row["claim_type"], reversed_date_fields=matched, canonical_date_fields=original))
            if implicated:
                out.append(dict(person_id=person_id,indexed_name=name,source_page=page,source_row=line,
                    army_ordinal=ordinal,canonical_date=canonical,reversed_date=reverse,implicated_claims=dict(implicated)))
    out.sort(key=lambda v:(v["source_page"],v["source_row"],v["army_ordinal"]))
    return dict(eligible_candidate_rows=scanned,people_with_reversible_candidate_dates=len(people),
        people_with_visible_army_cited_claims=len(claims),findings=out, status="manual_verification_required")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    a = parser.parse_args()
    with closing(open_ro(a.database)) as db:
        print(json.dumps(audit(db), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
