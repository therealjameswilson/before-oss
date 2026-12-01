"""Review exact Army leads without treating common names or post-OSS dates as work evidence."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P="b1192-p282-army-"
OUT=ROOT/"research/evidence-page282-army_batch-1192_2026-12-01.json"
CSV=ROOT/"research/army_review_decisions_2026-12-01_batch1192_page282_army.csv"
REVIEWER="Before OSS: page 282 Army comparison, printed names, and chronology"
CASES={
    8: Case("Joe H Long",460,"010542","306"),
    10: Case("Lavell A Long",461,"140641","316",occupation="Farm hand on a general farm",image=172,
             extra="The literal initialized name is unique in the census and the protected field agrees. No farm or employer is named."),
    13: Case("Sammie Long",461,"050542","878",occupation="Machine-shop or related work, not elsewhere classified",image=174,
             extra="The rare literal wartime given and family name occurs twice; this is the matching protected field. The category names no employer or assigned specialty."),
    14: Case("Samuel B Long",461,"171245","245",alignment="name_conflict"),
    15: Case("Samuel J Long",461,"150142","999",alignment="name_conflict"),
    25: Case("Anthony F Longo",461,"260443","949"),
    29: Case("Joseph A Lonie",461,"211145","302",
             extra="The matching name and field identify a November 1945 card only. Its date is after OSS ceased to exist; without an independent earlier source it supplies no pre-OSS occupation."),
    33: Case("Earl H Look",461,"080842","097",occupation="Manager or official, not elsewhere classified",image=171,
             extra="The category gives no organization, duties, or exact employment period."),
    39: Case("Virgil Looney",461,"170442","485",occupation="Welder or flame cutter (combined category)",image=174,
             extra="Three literal given and family names occur. This is the nonshared exact match; the code does not name a workplace or particular metal trade."),
    42: Case("Arthur Lopez",462,"060542","721"),
    45: Case("Salvador R Lopez",462,"301042","002"),
    46: Case("Anthony J Lopresti",462,"190643","105",alignment="name_conflict",spacing_only=True,
             extra="The Army record spaces the surname Lo Presti. No general-office role is assigned from spacing and field agreement alone."),
}
HOLDS={
    8: ("LONG JOE H",(34,3),
        "Three of 34 literal Army names agree on H. The exact field is a useful clue, but no separate unit, earlier location or dated workplace confirms the occupation for this person."),
    14: ("LONG AM EL B R",(64,1),
         "The card name is broken up and has an additional letter; the printed given name is Samuel. The exact field warrants examination of the original but does not show the two strings represent one person. Its December 1945 date would not support a pre-OSS role."),
    15: ("LONG SA UEL J",(64,4),
         "The card has a missing internal letter where the printed name is Samuel. Exact field and J. are a lead, not independent corroboration. The literal-name group is broad and no earlier occupation is adopted."),
    25: ("LONGO ANTHONY F",(28,1),
         "One of 28 literal Army names agrees on F. The exact field is one additional marker; a separate date, unit or locality is still needed before using the transportation category."),
    42: ("LOPEZ ARTHUR",(34,0),
         "Thirty-four literal Army names occur and the original has no middle name. The exact field alone is insufficient to select a mining category for the correct person."),
    45: ("LOPEZ SALVADOR R",(23,4),
         "Four of 23 literal Army names agree on R. The exact field is one strong clue, but an independent locality or unit is needed before treating the actor code as this person's occupation."),
}


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db,comparison=comparison,census=census,page=282,prefix=P,
        cases=CASES,reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed)
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==282}
    for row,(literal,counts,reason) in HOLDS.items():
        c=census["counts_by_printed_row"][str(row)]
        if (sum(c.values()),c.get("middle_agrees",0))!=counts:
            raise ValueError(f"Recheck namesake counts at 282/{row}.")
        r=rows[row]
        hit,=r["matches"]
        key,name=db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(r["person_id"],r["source_record_id"],hit["record_ordinal"])).fetchone()
        if name!=literal:
            raise ValueError(f"Recheck literal Army card at 282/{row}.")
        u,=[u for u in bundle["person_updates"] if u["person_id"]==r["person_id"]]
        a,=[a for a in bundle["research_attempts"] if a["person_id"]==r["person_id"]]
        action=(f"Box {CASES[row].box}: verify the signed name and first assignment, then require "
                "a separate contemporary locality or employer before adopting the candidate's occupation.")
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions=[(k,"plausible",reason) if k==key else (k,d,n) for k,d,n in decisions]
    lone=rows[29]["person_id"]
    u,=[u for u in bundle["person_updates"] if u["person_id"]==lone]
    a,=[a for a in bundle["research_attempts"] if a["person_id"]==lone]
    action="Box 461: seek a dated work or service statement from before his initial OSS appointment; the November 1945 comparison is later."
    u.update(next_action=action)
    a.update(next_action=action,rejection_reasons="The matched Army entry is dated after the OSS period. No independently dated pre-OSS role is identified.")
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison","name-census"):
        parser.add_argument("--"+label,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),
                          a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"]) for key,status,note in decisions)
