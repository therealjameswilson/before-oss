"""Review exact Army returns on page 266 without backdating post-OSS evidence."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1176-p266-army-"
OUT = ROOT / "research/evidence-page266-army_batch-1176_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1176_page266_army.csv"
REVIEWER = "Before OSS: exact Army review with an explicitly excluded 1946 occupation"
CASES = {
    1: Case("Alcide O Lanteigne",432,"040141","819",occupation="Textile manufacturing work, not elsewhere classified",image=173),
    3: Case("Thomas G Lantzas",432,"150443","502",occupation="Automobile manufacturing work, not elsewhere classified",image=175),
    6: Case("Raymond Lapalme",432,"070743","760",occupation="Filling station or parking lot attendant",image=174,
            extra="The combined category does not identify a filling station, let alone an oil-company employer."),
    9: Case("Renato E Lapietra",432,"230443","229",alignment="name_conflict",spacing_only=True),
    10: Case("Anthony S Lapinski",432,"250943","992",layout=RESERVE,occupation="Student (Army Reserve entry category)",image=304),
    11: Case("Andrew T Lapinsky",432,"170241","316",occupation="Farm hand, general farm",image=172),
    13: Case("Philias A Lapointe",432,"100343","134",occupation="Shipping or receiving clerk",image=171),
    14: Case("Veko C Laporte",433,"310842","993",alignment="name_conflict"),
    16: Case("George Lara",433,"290646","480",
             extra="The matching Army card is from June 1946, after OSS closed; its occupation is not evidence of earlier work."),
    18: Case("Peter M Laris",433,"270143","103",occupation="Checker (clerical category)",image=171),
    20: Case("Gerald A Lariviere",433,"300343","963",alignment="name_conflict"),
    21: Case("Roland L Lariviere",433,"230943","138",occupation="Stock clerk",image=171),
    22: Case("Rosaire A Lariviere",433,"161142","170",occupation="Sales clerk",image=171),
    23: Case("Leo G Laroche",433,"310342","134",occupation="Shipping or receiving clerk",image=171),
    24: Case("Frank J Larosa",433,"051142","238",alignment="name_conflict",spacing_only=True),
    26: Case("Joseph W Larre",433,"280842","226",occupation="Cook, except in private households",image=172),
    31: Case("Ingvald Larsen",433,"110642","107",occupation="Hotel clerk, not elsewhere classified",image=171),
    32: Case("Karl Larsen",433,"280742","387",occupation="Fishing or oyster harvesting worker",image=172),
    33: Case("Lars S Larsen",433,"170342","525",occupation="Carpenter",image=174),
    37: Case("Paul F Larsen",433,"131042","794",layout=RESERVE,occupation="Machinist’s apprentice",image=175),
}


def build(db,comparison,census,started,completed):
    bundle,decisions=build_exact_page(db,comparison=comparison,census=census,page=266,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    late,=[e for e in comparison["rows"] if e["page"]==266 and e["row"]==16]
    person=late["person_id"]
    update,=[u for u in bundle["person_updates"] if u["person_id"]==person]
    attempt,=[a for a in bundle["research_attempts"] if a["person_id"]==person]
    action="Box 433: recover the signed wartime employment or military history. The June 1946 entry cannot establish an earlier civilian occupation."
    update["next_action"]=action
    attempt.update(next_action=action,research_notes=update["identity_evidence"],
                   rejection_reasons="The matching June 1946 Army card postdates OSS dissolution; its occupational category is not projected backward.")
    return bundle,decisions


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
    with DECISIONS.open("w",newline="",encoding="utf-8") as fh:
        writer=csv.writer(fh,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
