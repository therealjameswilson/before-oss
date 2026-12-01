"""Adjudicate every exact Army field return on personnel index page 272."""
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

P = "b1182-p272-army-"
OUT = ROOT / "research/evidence-page272-army_batch-1182_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1182_page272_army.csv"
REVIEWER = "Before OSS: page 272 original index, exact-field Army entries and civilian categories"

CASES = {
    1: Case("Joseph E Leininger",444,"141242","992",layout=RESERVE,
            occupation="Student (Army civilian category)",image=304,
            extra="One of two literal names agrees on E. The Reserve entry names no institution."),
    8: Case("Thomas Leiter",444,"250742","242",alignment="name_conflict",
            extra="No recorded occupation or date from this substantively different candidate belongs on the Leiter profile."),
    10: Case("Harold B Leith",444,"230742","118",occupation="General industry clerk",image=171,
             extra="Two of four literal names agree on B. Only this record agrees on the original exact field; general industry is a category, not a company or sector-specific job."),
    13: Case("Lloyd H Leknas",444,"011242","575",
             occupation="Driller, mineral extraction or construction (combined category)",image=175,
             extra="This combined category cannot distinguish mineral extraction from construction or establish an oil employer."),
    21: Case("Roland F Lemay",444,"030543","964",
             occupation="Nonprocess work in manufacturing, not elsewhere classified",image=174,
             extra="There is one middle agreement in the literal Lemay name census. Do not transfer this exact match to the separately indexed Roland F. Lenay in Box 445."),
    25: Case("Harvey M Lemm",444,"231142","134",occupation="Shipping and receiving clerk",image=171,
             extra="The card names no warehouse, manufacturer, carrier or employer."),
    26: Case("Anatole Lemo",445,"031042","992",occupation="Student (Army civilian category)",image=304,
             extra="Both records agree on the printed given and family names and the exact field. Neither supplies an institution."),
    28: Case("Mal M Lemongelli",445,"221242","736",
             occupation="Chauffeur or bus, taxi, truck, or tractor driver (combined category)",image=174,
             extra="This category names neither the type of vehicle actually driven nor a company."),
    30: Case("Elmo L Lemons",445,"090343","581",occupation="Motor-vehicle mechanic or repair worker",image=175,
             extra="This exact match is separate from the Elmo, Carolton and William entries' distinct comparison work; no code transfers to Carolton or William."),
    31: Case("William L Lemons",445,"200143","716"),
    32: Case("Louis G Lenares",445,"041242","227",occupation="Waiter or waitress, except in a private household",image=172,
             extra="This category identifies no restaurant, hotel, institution or contract."),
    35: Case("Sidney H Lenington",445,"180143","097",occupation="Manager or official, not elsewhere classified",image=171,
             extra="Neither a particular organization nor a relationship to the adjacent Wilma T. Lenington is documented by this match."),
    37: Case("Anthony B Lenna",445,"291042","016",alignment="name_conflict",
             extra="A shared exact field does not supersede the substantively different recorded name."),
    41: Case("Spurgeon L Lennon",445,"070743","852",occupation="Industrial chemical production work (broad category)",image=173,
             extra="The code does not identify a chemical, plant, company or separate oil affiliation."),
    42: Case("Thomas C Lennon",445,"010442","002"),
    45: Case("Walter S Lenox",445,"051042","992",occupation="Student (Army civilian category)",image=304,
             extra="One of four literal Army names agrees on S.; no student institution or enrollment dates are established."),
}


def build(db,comparison,census,started,completed):
    bundle, decisions = build_exact_page(db,comparison=comparison,census=census,page=272,prefix=P,
        cases=CASES,reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    holds = {}
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==272}
    for row, expected in ((31,(22,4)),(42,(26,1))):
        counts = census["counts_by_printed_row"][str(row)]
        if (sum(counts.values()), counts.get("middle_agrees",0)) != expected:
            raise ValueError(f"Recheck the namesake population at 272/{row}.")
        item = rows[row]
        hit, = item["matches"]
        pid = item["person_id"]
        cid, = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,item["source_record_id"],hit["record_ordinal"])).fetchone()
        reason=(f"The exact field and printed name are a lead; {expected[1]} of {expected[0]} literal given-and-family "
                "names agree on the middle information. No independent second identifier beyond the name and protected "
                "field was found; neither the occupation nor the Army date is assigned to this profile.")
        action="Box 445: verify signed full middle name, service history and a separately dated locality or assignment."
        update, = [u for u in bundle["person_updates"] if u["person_id"]==pid]
        attempt, = [a for a in bundle["research_attempts"] if a["person_id"]==pid]
        update.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                      archival_review_priority="high",next_action=action)
        attempt.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        holds[cid]=reason
    return bundle, [(c,"plausible",holds[c]) if c in holds else (c,d,r) for c,d,r in decisions]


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
