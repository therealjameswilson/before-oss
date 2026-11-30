"""Save all reviewed exact Army hits on page 259 without transferring namesake data."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1169-p259-army-"
OUT = ROOT / "research/evidence-page259-army_batch-1169_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1169_page259_army.csv"
REVIEWER = "Before OSS: page 259 Army codebook and protected exact-field review"
CASES = {
    2: Case("Edward D Kremb",420,"141243","118",occupation="General industry clerk",image=171),
    7: Case("Clifford W Kretser",420,"190241","134",occupation="Shipping or receiving clerk",image=171),
    10: Case("Charles H Krey",420,"120243","992",occupation="Student category",image=304),
    22: Case("Anthony F Krisak",421,"220444","542",alignment="name_conflict"),
    23: Case("David M Krisch",421,"120343","721",occupation="Mining or mining-machine operation",image=174),
    27: Case("Randolf M Kristiansen",421,"160343","770",alignment="name_conflict"),
    28: Case("Andrew F Kristovich",421,"250642","057",occupation="Athlete, sports instructor, or sports official",image=171),
    30: Case("Alexander S Krivokapich",421,"230443","591",preserve_status="conflicting_sources",prior_attempts=1,
             extra="The matching entry supports only the stated April 1943 Army entry. Do not substitute an OSS date or add an extra civilian occupation from the code; the board's named occupations and unresolved date conflict remain."),
    34: Case("Teddy L Krohn",421,"160940","639",occupation="Miscellaneous finished lumber products manufacturing work",image=173),
    38: Case("Henry Kropp",422,"021041","316",occupation="Farm hand on a general farm",image=172),
    41: Case("Milan Krpan",422,"110543","827",alignment="name_conflict"),
    42: Case("Francis J Kruckosky",422,"150542","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174,
             extra="Do not transfer the occupation to the separately printed Francis S. Kruckosky."),
    44: Case("Alfred C Krueger",422,"100641","583",occupation="Mechanic or repair worker, not elsewhere classified",image=177),
    46: Case("Burford A Kruger",422,"310746","097",alignment="name_conflict",
             extra="The retrieved 1946 date is also postwar and cannot establish an earlier role."),
}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,d=build_exact_page(db,comparison=json.loads(a.comparison.read_text()),census=json.loads(a.name_census.read_text()),
            page=259,prefix=P,cases=CASES,reviewer=REVIEWER,access_date=DATE,started=a.started,completed=a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerows(("candidate_match",cid,decision,note,REVIEWER,b["bundle_version"]) for cid,decision,note in d)
