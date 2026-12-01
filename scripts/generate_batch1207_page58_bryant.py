"""Adjudicate the open page 58 Army comparison without assigning a namesake's work."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.list_source_inspection_gaps import select_gaps

P = "b1207-p58-bryant-"
REVIEWER = "Before OSS: page 58 original and independently repeated Army comparison"
OUT = ROOT / "research/evidence-page58-bryant_batch-1207_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1207_page58_bryant.csv"


def build(db, comparison, started, completed):
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != (ARMY_BULK_SHA256, ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned Army file coverage and byte verification.")
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    pending = select_gaps(db, page=58, limit=10)["people"]
    if len(pending) != 1 or (pending[0]["row_in_page"], pending[0]["display_name"], pending[0]["attempts"]) != (
        25, "Clyde C Bryant Jr.", 7,
    ):
        raise ValueError("Recheck the inspection-gap selection on page 58.")
    pid = pending[0]["person_id"]
    item, = (item for item in comparison["rows"] if (item["page"], item["row"]) == (58,25))
    hit, = item["matches"]
    if (item["person_id"],item["comparison_basis"],item["shared_identifier"],hit["name_alignment"],hit["name_conflict_class"]) != (
        pid,"exact_eight_digit",False,"name_conflict","substantive_name_difference",
    ):
        raise ValueError("The linked original or identity comparison changed.")
    source_id, status, previous, box, last, first, middle, rank = db.execute("""
        SELECT s.source_record_id,p.research_status,p.research_attempt_number,s.box_number,
               s.last_name_raw,s.first_name_raw,s.middle_initial_raw,s.rank_raw
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=58 AND s.source_row_number=25 AND p.person_id=?
    """,(pid,)).fetchone()
    if (source_id,status,previous,box,last,first,middle,rank) != (
        item["source_record_id"],"in_progress",15,89,"Bryant","Clyde, Jr.","C",None,
    ):
        raise ValueError("Recheck printed fields and all attempts, including planned requests.")
    key, army_name, ordinal, candidate_alignment = db.execute("""
        SELECT candidate_match_id,json_extract(evidence_json,'$.army_name'),
               json_extract(evidence_json,'$.bulk_record_ordinal'),json_extract(evidence_json,'$.name_alignment')
        FROM candidate_matches WHERE person_id=? AND match_assessment='unreviewed'
             AND json_extract(evidence_json,'$.source_record_id')=?
    """,(pid,source_id)).fetchone()
    if (army_name,ordinal,candidate_alignment) != ("HUGHES WISHARD C",hit["record_ordinal"],"name_conflict"):
        raise ValueError("Review the comparison name separately before rejecting a candidate.")
    index,army,tech,_ = official()
    docs = [dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=58",archival_identifier="RG 226, Entry A1-224, Box 89",
                 locator="Printed p. 58, row 25; Clyde, Jr., C.; protected fields withheld"),
            dict(army,key=P+"army",locator="Pinned Army exact field comparison, record ordinal 6003193; candidate name differs"),
            dict(tech,key=P+"tech",locator="Army fixed-width layout documentation, PDF images 44–46")]
    reason = ("The original spells Bryant and prints Clyde, Jr., with C. The exact nonshared field is attached to a "
              "substantively different given and family name in the Army file. Reject that candidate without "
              "transferring its occupation, service date, or branch. Same-initial cemetery and much later "
              "public-record searches do not independently identify this filing.")
    action = ("Box 89: request the signed full name and verify the original field against a second dated locality or "
              "service record. Establish the earliest documented assignment and prior civilian work separately.")
    bundle = dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date="2026-12-01") for d in docs],
        person_updates=[dict(person_id=pid,identity_status="conflicting",identity_evidence=reason,research_status="conflicting_sources",
                             manual_review_required=True,archival_review_priority="high",next_action=action)],
        research_attempts=[dict(key=P+"attempt",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=previous+1,started_at=started,completed_at=completed,query_text="Clyde C. Bryant Jr.: printed p. 58/25; exact Army comparison; variant names and wartime employment discovery",
            query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(docs),
            research_notes=reason,rejection_reasons=reason,next_action=action,research_agent_version=P+"v1")])
    return bundle,("candidate_match",key,"rejected",reason,REVIEWER,bundle["bundle_version"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decision = build(db,json.loads(args.comparison.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(decision)
