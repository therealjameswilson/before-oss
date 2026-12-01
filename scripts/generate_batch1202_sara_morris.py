"""Record a qualified Sara N. Morris occupation after reviewing the raw match."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS, _eligible_rows, _verified_scan,
)
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT

P = "b1202-p330-sara-morris-"
OUT = ROOT / "research/evidence-page330-sara-morris_batch-1202_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1202_sara_morris.csv"
REVIEWER = "Before OSS: second-pass inspection of a printed WAAC-prefix comparison"


def build(db, army_file, census, started, completed):
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"],
        census["counts_by_printed_row"]["34"]) != (
        ARMY_BULK_SHA256, ARMY_BULK_RECORDS, 330, {"middle_agrees": 1}
    ) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Recheck the original page census and review date.")
    db.row_factory = sqlite3.Row
    indexed, eligible = _eligible_rows(db, source_page=330, row_start=34, row_end=34, include_waac_prefix=True)
    hits, n, _, _ = _verified_scan(army_file, indexed, ARMY_BULK_SHA256)
    hit, = hits
    if (eligible, n, hit.army_name, hit.alignment, hit.comparison_basis, hit.shared_identifier,
        hit.card_layout, hit.entry_date_code, hit.occupation_code) != (
        1, ARMY_BULK_RECORDS, "MORRIS SARA N", "name_agrees", PRINTED_BASIS, False, "enlistment", "230243", "137"
    ):
        raise ValueError("Reinspect the original and the pinned Army candidate.")
    row, = db.execute("""
        SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,s.rank_raw,s.box_number
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=330 AND s.source_row_number=34
    """).fetchall()
    if tuple(row) != (hit.person_id, "Sara N Morris", "no_reliable_result_after_protocol", 2, "T/Sgt", 539):
        raise ValueError("Do not replace a different person's or later reviewed disposition.")
    candidate, = db.execute("""
        SELECT match_assessment,json_extract(evidence_json,'$.bulk_record_ordinal')
        FROM candidate_matches WHERE candidate_match_id=? AND person_id=?
    """, (hit.candidate_id, hit.person_id)).fetchall()
    if tuple(candidate) != ("unreviewed", hit.ordinal):
        raise ValueError("Recheck the original saved lead and decision.")
    person = hit.person_id
    identity = ("The complete initialized index name and its unshared printed WAAC-prefix field both agree with one "
                "pinned Army enlistment record. It is also the only literal Sara Morris entry in that file.")
    timing = ("The Army entry of February 23, 1943 records civilian category 1-37. This records a category, not a "
              "named employer, date of actual work, or a role immediately before OSS. The first OSS date is unknown.")
    action = "Box 539: locate the signed work statement and first OSS orders for the exact job, employer and dates."
    statement = ("Sara N. Morris’s dated Army enlistment entry records the civilian group of "
                 "stenographers and typists.")
    idx, army, tech, code = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=330",
             archival_identifier="RG 226, Entry A1-224, Box 539", locator="Printed p. 330, row 34; protected field withheld"),
        dict(army, key=P+"army", locator="Enlistment entry dated 1943-02-23; protected field withheld"),
        dict(tech, key=P+"tech", locator="PDF image 44; enlistment-card layout, civilian-occupation positions"),
        dict(code, key=P+"code", locator="PDF image 171; category 1-37, Stenographers and typists"),
    ]
    return dict(bundle_version=P+"v1", reviewer=REVIEWER, sources=[dict(d, access_date="2026-12-01") for d in docs],
        affiliations=[dict(key=P+"category", person_id=person, role_title="Stenographers and typists",
            occupation="Stenographers and typists", relationship_type="unknown", date_precision="Recorded 1943-02-23; work dates unknown",
            pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
            claim_confidence="medium", source_quality=A, publication_status="publish_qualified", research_notes=timing)],
        claims=[dict(key=P+"claim", person_id=person, affiliation_key=P+"category", claim_type="occupation",
            claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=identity, match_notes=identity,
            temporal_assessment=timing, source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
            sources=[dict(source_key=P+k, support_type="context_only" if k in ("index", "tech") else "supports")
                     for k in ("index", "army", "tech", "code")])],
        person_updates=[dict(person_id=person, identity_status="high_confidence", identity_evidence=identity,
            research_status="occupation_only_found", manual_review_required=True, archival_review_priority="high", next_action=action)],
        research_attempts=[dict(key=P+"attempt", person_id=person, source_adapter="manual_primary_source_review", attempt_number=3,
            started_at=started, completed_at=completed, query_text="Printed p. 330/34: Sara N. Morris; printed prefix, Army entry and historical occupation group.",
            query_variant_type="army_record_and_temporal_review", outcome="source_reviewed", sources_reviewed=4,
            research_notes=identity+" "+timing, rejection_reasons="No exact job, employer or earliest OSS posting in these sources.",
            next_action=action, research_agent_version=P+"v1")]), (hit.candidate_id, identity)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "army-file", "name-census"):
        parser.add_argument("--"+flag, required=True, type=Path)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        evidence, (candidate, rationale) = build(db, args.army_file, json.loads(args.name_census.read_text()), args.started, args.completed)
    EvidenceBundle.model_validate(evidence)
    OUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", candidate, "accepted", rationale, REVIEWER, evidence["bundle_version"]))
