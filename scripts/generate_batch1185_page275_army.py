"""Review the ten exact source-row hits, preserving the linked Ira Levy duplicate."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1185-p275-army-"
OUT = ROOT / "research/evidence-page275-army_batch-1185_2026-12-01.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-12-01_batch1185_page275_army.csv"
REVIEWER = "Before OSS: page 275 exact-field adjudication, occupation codebook and separate original rows"

CASES = {
    13: Case("Moses Levine",449,"311241","006",occupation="Author, editor or reporter (combined category)",image=170,
             extra="The code identifies neither the exact job nor a publisher."),
    15: Case("Stuart M Levine",449,"240243","992",occupation="Student (Army civilian category)",image=304,
             extra="This match is for the original at row 15 only. The separately printed initialized name at row 16 has no such corroboration."),
    20: Case("Armand S Levy",449,"180841","081",occupation="Advertising agent (Army civilian category)",image=171,
             extra="The code identifies neither an agency, client, nor a payroll employer."),
    24: Case("Ira N Levy",449,"031042","992",layout=RESERVE,occupation="Student (Army civilian category)",image=304,
             extra="Two original appearances already linked to this person both retrieve this same Reserve card, counted only once. The card does not name a school."),
    25: Case("Ira N Levy",449,"031042","992",layout=RESERVE,
             extra="This separate printed appearance is already linked to the same person and retrieves the identical Army Reserve card as row 24; it is not a second reviewed person."),
    31: Case("Rene N Levy",449,"030242","081",occupation="Advertising agent (Army civilian category)",image=171,
             extra="This is a category, not a particular firm or contract. No accent is supplied by the original."),
    32: Case("Robert T Levy",449,"240642","091",alignment="middle_disagreement",
             extra="The candidate's recorded middle information differs from the original. Do not adopt its date or work category."),
    34: Case("Selig Levy",450,"150642","105",occupation="General office clerk",image=171,
             extra="Neither an employer nor the exact relationship of the occupation to the first OSS date is established."),
    38: Case("Chester J Lewandowski",450,"230843","581"),
    43: Case("Walter G Lewin",450,"050942","097",occupation="Manager or official, not elsewhere classified",image=171,
             extra="The protected field corroborates this initialized name, not a particular office, company or relationship to Kurt Lewin."),
}


def build(db,comparison,census,started,completed):
    bundle,decisions=build_exact_page(db,comparison=comparison,census=census,page=275,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed)
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==275}
    l,r=rows[24],rows[25]
    if (l["person_id"]!=r["person_id"] or l["source_record_id"]==r["source_record_id"]
        or l["matches"]!=r["matches"]):
        raise ValueError("Recheck whether both preserved source rows still point to one Army card and one person.")
    duplicated=l["person_id"]
    n,people,fields=db.execute("""
        SELECT count(*),count(DISTINCT l.person_id),count(DISTINCT s.serial_number_normalized)
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE s.source_page=275 AND s.source_row_number IN (24,25)
    """).fetchone()
    if (n,people,fields)!=(2,1,1):
        raise ValueError("Reconcile the original shared field without changing the source rows.")
    # Retain both candidate dispositions but only one person update and one research outcome.
    positions=[i for i,v in enumerate(bundle["person_updates"]) if v["person_id"]==duplicated]
    if len(positions)!=2:
        raise ValueError("Expected exactly two equivalent source-row reviews for Ira N. Levy.")
    del bundle["person_updates"][positions[1]]
    bundle["research_attempts"]=[a for a in bundle["research_attempts"] if a["key"]!=P+"attempt-25"]
    claim,=[c for c in bundle["claims"] if c["person_id"]==duplicated]
    claim["sources"][0]["locator_override"]="Printed p. 275, rows 24 and 25, Box 449; both originals remain"
    for u in (v for v in bundle["research_attempts"] if v["person_id"]==duplicated):
        u["query_text"]="Printed p. 275, rows 24 and 25: Ira N. Levy; both appearances compared with one Reserve card."
    # A common initialized name plus one field merits a second independent identity marker.
    totals=census["counts_by_printed_row"]["38"]
    if (sum(totals.values()),totals.get("middle_agrees",0))!=(17,4):
        raise ValueError("Reevaluate the namesake population for Chester J. Lewandowski.")
    item=rows[38]
    hit,=item["matches"]
    cid,=db.execute("""
        SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
        AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
    """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchone()
    reason=("Four of seventeen literal Army names agree on J. The exact field is a meaningful lead, but no independent "
            "second marker beyond name and field establishes the identity. Neither the date nor the work category transfers.")
    action="Box 450: verify full J., original service chronology and a separately dated locality or first posting."
    update,=[u for u in bundle["person_updates"] if u["person_id"]==item["person_id"]]
    attempt,=[a for a in bundle["research_attempts"] if a["person_id"]==item["person_id"]]
    update.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                  archival_review_priority="high",next_action=action)
    attempt.update(research_notes=reason,rejection_reasons=reason,next_action=action)
    return bundle,[(c,"plausible",reason) if c==cid else (c,d,r) for c,d,r in decisions]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                              args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,state,note,REVIEWER,bundle["bundle_version"]) for cid,state,note in decisions)
