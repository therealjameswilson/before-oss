"""Review both exact-field Army returns on page 273 without merging duplicates."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1183-p273-army-"
OUT = ROOT / "research/evidence-page273-army_batch-1183_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1183_page273_army.csv"
REVIEWER = "Before OSS: first page 273 Army records, occupation code and duplicate safeguards"
CASES = {
    2: Case("Rudolph H Lentz",445,"290143","127",occupation="Post-office clerk (Army civilian category)",image=171,
            extra="Both literal candidates agree on H.; only the dated card corroborated by the printed field is used. No office, hiring authority or salary record is identified."),
    4: Case("Edward Leon",446,"290842","589",layout=RESERVE),
}


def build(db,comparison,census,started,completed):
    bundle,decisions=build_exact_page(db,comparison=comparison,census=census,page=273,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    matches=db.execute("""
        SELECT s.source_row_number,p.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=273 AND s.box_number=446
        AND p.possible_duplicate_group='p273-edward-leon-b620' ORDER BY 1
    """).fetchall()
    if [r for r,p in matches]!=[3,4] or len({p for r,p in matches})!=2:
        raise ValueError("Recheck both original Edward Leon records.")
    counts=census["counts_by_printed_row"]["4"]
    if (sum(counts.values()),counts.get("middle_agrees",0))!=(10,0):
        raise ValueError("Recheck the Edward Leon literal-name population.")
    pid=matches[1][1]
    u,=[a for a in bundle["person_updates"] if a["person_id"]==pid]
    a,=[a for a in bundle["research_attempts"] if a["person_id"]==pid]
    reason=("The exact field returns an uninitialed Edward Leon in the Army Reserve, but the printed index has two "
            "separate uninitialed Edward Leon entries and ten literal Army candidates. No independent second "
            "identifier resolves the common name, and the broad category does not establish any particular role.")
    follow="Box 446: compare both signed files with the Reserve entry; verify a full middle name or locality and separately dated service or work."
    u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
             archival_review_priority="high",next_action=follow)
    a.update(research_notes=reason,rejection_reasons=reason,next_action=follow)
    return bundle,[decisions[0],(decisions[1][0],"plausible",reason)]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,d=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,state,note,REVIEWER,b["bundle_version"]) for cid,state,note in d)
