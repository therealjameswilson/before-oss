"""Review all exact Army returns on page 271 after the earlier discovery pass."""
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

P = "b1181-p271-army-"
OUT = ROOT / "research/evidence-page271-army_batch-1181_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1181_page271_army.csv"
REVIEWER = "Before OSS: page 271 exact-field review after Library of Congress discovery"
CASES = {
    3: Case("Robert E Lee",442,"280144","061"),
    6: Case("Tai M Lee",442,"220143","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver (combined category)",
            image=174,extra="Only one literal candidate agrees on the middle portion. The category does not establish a transport company or nationality."),
    13: Case("Morton H Leeds",442,"190842","902",layout=RESERVE,
             occupation="Automobile manufacturing work, not elsewhere classified",image=174,
             extra="The file names neither a car maker nor an exact factory job."),
    18: Case("Raymond F Leever",442,"170441","101",alignment="name_conflict",
             extra="The earlier Army date and code belong to a different recorded name and cannot transfer to this profile."),
    19: Case("Irifon (NMI) Lefakis",443,"141142","226",alignment="name_conflict",
             extra="The original prints Irifon and (NMI); neither is a reason to substitute a different given name."),
    21: Case("Eugene W Lefedvre",443,"140643","155",alignment="name_conflict",
             extra="The original surname is Lefedvre; the neighboring Lefebvre filing is also separate."),
    25: Case("Herbert P Lefler",443,"280543","134",occupation="Shipping and receiving clerk",image=171,
             extra="The exact field belongs to this row, not the separately printed identical name at row 26."),
    30: Case("Robert L Legault",443,"180244","992",alignment="name_conflict",spacing_only=True,
             extra="Do not assign enrollment or a school from the spacing-variant lead alone."),
    31: Case("Anthony J Legaz",443,"050443","992",occupation="Student (Army civilian category)",image=304,
             extra="This category identifies no school, attendance date, degree or civilian job."),
    37: Case("Raymond D Lehman",443,"031242","110",occupation="Printing or publishing clerk, not elsewhere classified",image=171,
             extra="One of the literal names agrees on D. The exact field narrows the identity, not a particular newspaper or publisher."),
    40: Case("Norman H Lehr",443,"141242","001",layout=RESERVE,
             occupation="Accountant or auditor (combined category)",image=170,
             extra="The Reserve code gives no firm, professional license, or exact date of earlier paid work."),
    43: Case("Robert M Leiberger",444,"050343","050",occupation="Laboratory technician or assistant (combined category)",image=171,
             extra="Keep the differently spelled Lieberger dossier on p. 277 separate; the exact match does not name a laboratory."),
    44: Case("Maurie Leibovitz",444,"121242","992",occupation="Student (Army civilian category)",image=304,
             extra="The record does not distinguish types of schooling, duration, or employer."),
    46: Case("William Leick",444,"280744","517",alignment="name_conflict",
             extra="An identical protected field does not overcome a substantively different literal name."),
}


def build(db,comparison,census,started,completed):
    b,decisions=build_exact_page(db,comparison=comparison,census=census,page=271,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    for cluster, expected in (
        ("p271-herbert-p-lefler-b620",[(271,25),(271,26)]),
        ("p271-robert-m-leiberger-lieberger-b620",[(271,43),(277,12)]),
    ):
        members=db.execute("""
            SELECT s.source_page,s.source_row_number,p.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE p.possible_duplicate_group=? ORDER BY s.source_page,s.source_row_number
        """,(cluster,)).fetchall()
        if [r[:2] for r in members]!=expected or len({r[2] for r in members})!=2:
            raise ValueError(f"Recheck separate original records in {cluster}.")
    literal=census["counts_by_printed_row"]["3"]
    if (sum(literal.values()),literal.get("middle_agrees",0))!=(963,464):
        raise ValueError("Recheck the Robert E. Lee namesake population.")
    item,=[r for r in comparison["rows"] if r["page"]==271 and r["row"]==3]
    pid=item["person_id"]
    hit,=item["matches"]
    cid,=db.execute("""
        SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
        AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
    """,(pid,item["source_record_id"],hit["record_ordinal"])).fetchone()
    reason=("The exact field and initialized name are a lead; 464 of 963 literal Army given-and-family names agree "
            "on the middle information. No independent second marker beyond name and field establishes this common name's previous work.")
    action="Box 442: verify the full middle name, locality and signed service or civilian records before assigning an occupation."
    u,=[u for u in b["person_updates"] if u["person_id"]==pid]
    a,=[a for a in b["research_attempts"] if a["person_id"]==pid]
    u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
             archival_review_priority="high",next_action=action)
    a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
    return b,[(c,"plausible",reason) if c==cid else (c,state,note) for c,state,note in decisions]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerows(("candidate_match",cid,state,note,REVIEWER,b["bundle_version"]) for cid,state,note in decisions)
