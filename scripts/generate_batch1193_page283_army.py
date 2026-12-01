"""Review page 283 Army cards using the dated record, name, and historical codebook."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1193-p283-army-"
OUT = ROOT / "research/evidence-page283-army_batch-1193_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1193_page283_army.csv"
REVIEWER = "Before OSS: printed page 283, Army entries and historical occupation coding"
CASES = {
    1: Case("Benjamin Lopresto",462,"210942","992",layout=RESERVE,alignment="name_conflict"),
    2: Case("Raymond C Loraski",462,"280443","992",occupation="Student category",image=304,
            extra="The literal initialized name is unique in the census; the card does not name a school."),
    4: Case("Donald G/J Lord",462,"180144","992"),
    7: Case("Robert A Lord",462,"221242","170"),
    9: Case("Joseph P Lordi",463,"170942","695",layout=RESERVE,
            occupation="Inter-industry metalworking, not elsewhere classified",image=174,
            extra="One of four literal names agrees on P., and the exact nonshared field independently agrees. The code gives no employer or precise trade."),
    10: Case("Fred Lorenz",463,"270443","002"),
    11: Case("George E Lorenz",463,"060543","882"),
    12: Case("Emanuel A Lorenzakis",463,"041241","316",alignment="name_conflict"),
    14: Case("Fedder T Lorenzen",463,"150944","306",occupation="General farmer",image=172,
             extra="The literal initialized name is unique in the Army census; a European record for a person who died in 1918 is not used. No particular farm or ownership status is identified."),
    15: Case("John Lorfing",463,"170742","745",occupation="Gateman or train caller (combined category)",image=174,
             extra="Two literal Army names occur; the exact field distinguishes this card. There is no named railroad or crew."),
    19: Case("Frederick A Lory",463,"301042","992",layout=RESERVE,occupation="Student category",image=304,
             extra="The one literal initialized name agrees. The entry does not establish a school or period of enrollment."),
    20: Case("Nicos C Los",463,"160343","502",
             extra="The literal initialized name is unique. The contemporary index lists 7-02 and 9-02, not the recorded 5-02; no occupational mapping or workplace is adopted."),
    22: Case("Walter N Losey Jr.",463,"100443","992",occupation="Student category",image=304,
             extra="One of four literal names agrees on N.; this nonshared exact record also supplies the Junior suffix. The entry does not identify a school."),
    24: Case("Nicholas J Losquadro",463,"280443","266",occupation="Police or detective work, public service",image=172,
             extra="The exact nonshared field and J. agree; the other literal name lacks a middle initial. No department, city, or separate job title is established."),
    34: Case("Antones Loukas",463,"220842","788",alignment="name_conflict"),
    35: Case("Virgil L Lounsberry",463,"070441","316",occupation="Farm hand on a general farm",image=172,
             extra="The literal initialized name is unique in the census. The category does not name a farm, and the date predates the OSS period."),
}
# Additional handwritten or common-name decisions. Counts count literal Army
# first+last names; the comparison's shared- or exact-field logic is independent.
ADJUDICATIONS = {
    1: ("LO PR O I",(0,0),"plausible",
        "The Army name is incomplete and internally spaced, and does not preserve a readable Benjamin. The exact field is a review lead, not proof that the student category belongs to him."),
    4: ("LORD DONALD G",(17,1),"plausible",
        "The index has G/J in the middle field; the matching card prints G only. One of 17 literal Army names matches the first printed alternative. A signed identity or independently dated unit is needed before choosing G and assigning the student category."),
    7: ("LORD ROBERT A",(45,4),"plausible",
        "Four of 45 literal Army names agree on A. The exact field is a strong lead but no separate unit, career statement or dated locality corroborates this common-name record."),
    10: ("LORENZ FRED",(6,0),"plausible",
         "Six literal Army names occur. The printed original has no middle name, and the exact field is the only identifier beyond a common name. No candidate work category is adopted."),
    11: ("LORENZ GEORGE E",(11,4),"plausible",
         "Four of 11 literal Army names agree on E. Exact-field agreement helps, but the common name requires independent chronology or locality before adopting an industry category."),
    12: ("HUGHES TALMADGE B",(0,0),"rejected",
         "The exact field returns a materially different full name in the Army record, not an alternative spelling of Emanuel A. Lorenzakis. No work category or date transfers."),
    34: ("NOA WILLIAM J",(0,0),"rejected",
         "The exact field returns a materially different full name, not Antones or Antonios Loukas. No work category, geographic origin, or assignment transfers."),
}


def build(db, comparison, census, started, completed):
    b, decisions = build_exact_page(db,comparison=comparison,census=census,page=283,prefix=P,
        cases=CASES,reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==283}
    for row,(literal,counts,decision,reason) in ADJUDICATIONS.items():
        c = census["counts_by_printed_row"][str(row)]
        if (sum(c.values()),c.get("middle_agrees",0))!=counts:
            raise ValueError(f"Recheck the literal census at 283/{row}.")
        item = rows[row]
        hit, = item["matches"]
        key, name = db.execute("""
            SELECT candidate_match_id, json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchone()
        if name != literal:
            raise ValueError(f"Recheck the compared card at 283/{row}.")
        u, = [u for u in b["person_updates"] if u["person_id"]==item["person_id"]]
        a, = [a for a in b["research_attempts"] if a["person_id"]==item["person_id"]]
        action = (f"Box {CASES[row].box}: verify the signed name, service field and earliest duty. "
                  "Find a separate dated work or locality record before using the candidate.")
        identity, status = ("ambiguous","needs_identity_review") if decision=="plausible" else ("conflicting","conflicting_sources")
        u.update(identity_status=identity,identity_evidence=reason,research_status=status,
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions = [(k,decision,reason) if k==key else (k,d,n) for k,d,n in decisions]
    return b,decisions


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison","name-census"):
        p.add_argument("--"+label,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),
                          a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"]) for key,status,note in decisions)
