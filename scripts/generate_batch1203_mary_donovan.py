"""Adjudicate the last uninspected printed-prefix lead without merging namesakes."""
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
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1203-p122-mary-donovan-"
OUT = ROOT / "research/evidence-page122-mary-donovan_batch-1203_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1203_mary_donovan.csv"
REVIEWER = "Before OSS: page 122 distinct Donovan filings and printed prefix"


def build(db, archive, census, started, completed):
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"],
        census["counts_by_printed_row"]["6"]) != (
        ARMY_BULK_SHA256,ARMY_BULK_RECORDS,122,{"middle_agrees":2,"middle_differs":3}
    ) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Recheck the pinned Mary Donovan census.")
    db.row_factory = sqlite3.Row
    indexed, eligible = _eligible_rows(db,source_page=122,row_start=6,row_end=6,include_waac_prefix=True)
    hits,n,_,_ = _verified_scan(archive,indexed,ARMY_BULK_SHA256)
    hit, = hits
    if (eligible,n,hit.army_name,hit.alignment,hit.comparison_basis,hit.shared_identifier,hit.card_layout,
        hit.entry_date_code,hit.occupation_code) != (
        1,ARMY_BULK_RECORDS,"DONOVAN MARY A","name_agrees",PRINTED_BASIS,False,"enlistment","170743","133"
    ):
        raise ValueError("Recheck the unduplicated printed-field match.")
    db.row_factory = None
    candidate, = db.execute("""
        SELECT match_assessment,json_extract(evidence_json,'$.bulk_record_ordinal')
        FROM candidate_matches WHERE candidate_match_id=? AND person_id=?
    """,(hit.candidate_id,hit.person_id)).fetchall()
    if candidate != ("unreviewed",hit.ordinal):
        raise ValueError("Refuse to replace a prior candidate decision.")
    if db.execute("""
        SELECT s.source_row_number,p.display_name,s.rank_raw,p.person_id FROM source_records s
        JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE source_page=122 AND source_row_number IN (5,6) ORDER BY s.source_row_number
    """).fetchall()[1] != (6,"Mary A Donovan","2nd Lt",hit.person_id):
        raise ValueError("Recheck the lieutenant case among adjacent Donovan originals.")
    other, = db.execute("""
        SELECT p.person_id FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE source_page=122 AND source_row_number=5 AND p.display_name='Mary G Donovan'
    """).fetchall()
    if other[0] == hit.person_id:
        raise ValueError("Keep the adjacent Mary Donovan originals separate.")
    previous = db.execute("SELECT source_adapter,outcome,sources_reviewed FROM research_attempts WHERE person_id=?",
                          (hit.person_id,)).fetchall()
    if previous != [("loc","candidate_found",0)]:
        raise ValueError("This is not the single earlier discovery-only attempt.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=122",
             archival_identifier="RG 226, Entry A1-224, Box 194",locator="Printed p. 122, rows 5–6; adjacent Mary Donovan originals"),
        dict(army,key=P+"army",locator="July 1943 enlistment candidate, literal census and exact protected field; protected value withheld"),
        dict(source(P+"act","https://www.govinfo.gov/content/pkg/STATUTE-57/pdf/STATUTE-57-Pg371.pdf#page=1",
               "Act establishing the Women’s Army Corps in the Army of the United States",
               "United States Congress","United States Statutes at Large","1943-07-01",
               "57 Stat. 371–372; transition and appointment context only; provides no individual appointment",A),
             archival_identifier="Public Law 78-110; 57 Stat. 371"),
    ]
    rationale = (
        "The July 1943 Army entry agrees on the initialized name and nonshared printed field, but two literal "
        "Mary A. Donovan Army records exist. The initial enlistment entry does not prove the later rank of "
        "second lieutenant in the index. The July 1943 Act explains the corps transition, not this officer’s appointment."
    )
    outcomes = {6:("Mary A Donovan",194,"candidate_found",1,"ambiguous","needs_identity_review",None,rationale,
        "Box 194: locate the signed full middle name and dated commission or station assignment. Leave the adjacent Mary G. Donovan original separate.",
        ("army","act"),[])}
    bundle = assemble(db,started,completed,docs,[],outcomes,prefix=P,page=122,reviewer=REVIEWER)
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    bundle["person_updates"][0]["archival_review_priority"] = "high"
    bundle["research_attempts"][0].update(query_text="Printed p. 122/6: Mary A. Donovan; literal census, protected field, Army enlistment and commission chronology.",
        rejection_reasons="The 1946 Waterbury Democrat discovery page did not provide an inspectable wartime bridge. No occupation, military handoff or dates transfer from the held candidate.")
    return bundle, (hit.candidate_id,rationale)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","army-file","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle, (candidate,rationale) = build(db,args.army_file,json.loads(args.name_census.read_text()),
                                              args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", candidate, "plausible", rationale, REVIEWER, bundle["bundle_version"]))
