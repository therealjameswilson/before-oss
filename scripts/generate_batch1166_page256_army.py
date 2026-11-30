"""Resolve the exact Army comparisons for printed page 256, without printing identifiers."""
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

P = "b1166-p256-army-"
OUT = ROOT / "research/evidence-page256-army_batch-1166_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1166_page256_army.csv"
REVIEWER = "Before OSS evidence review: dated Army categories and conflicting names, printed page 256"
CASES = {
    2: Case("Mihail G Kondos",416,"110543","226",occupation="Cook, except in a private household",image=172),
    8: Case("Robert B Konikow",416,"250543","006",occupation="Author, editor or reporter",image=170),
    12: Case("Erhardt P Konopka",416,"110942","685",occupation="Welder or flame cutter",image=174),
    15: Case("Emanuel E Kontonicolas",416,"190543","226",occupation="Cook, except in a private household",image=172),
    16: Case("Constantine C Kontos",416,"301142","056",occupation="Photographer",image=171),
    18: Case("John Kontra",416,"150443","685",occupation="Welder or flame cutter",image=174),
    20: Case("Edwin D Koons",416,"210743","011",occupation="College president, professor or instructor",image=170),
    22: Case("Laur P Koozmin",416,"040642","444",occupation="Compositor or typesetter",image=173),
    25: Case("George F Kopecky",416,"230942","030",occupation="Primary-school or kindergarten teacher",image=171),
    26: Case("Henry Kopelow",416,"180941","227",occupation="Waiter or waitress, except in a private household",image=172),
    28: Case("Paul L Kopicki",416,"190743","965",occupation="Nonprocess manufacturing work, not elsewhere classified",image=174),
    31: Case("Carl F Kopp",416,"150743","992",occupation="Student category",image=304),
    32: Case("Charles E Kopp",416,"081242","776",layout=RESERVE,alignment="name_conflict",
             extra="The adjacent Charles E. Kopp is a separate filing with a different protected field; his evidence is not transferred."),
    33: Case("Charles E Kopp",417,"170243","685",occupation="Welder or flame cutter",image=174,
             extra="This comparison pertains only to the sergeant filing in Box 417, not the other Charles E. Kopp."),
    35: Case("Paul F Koppel",417,"090242","387",occupation="Fisherman or oysterman",image=172),
    36: Case("Henri Kops",417,"030643","031",occupation="Secondary-school teacher or principal",image=171),
    37: Case("Edward Korab",417,"041142","992",layout=RESERVE,occupation="Student category",image=304),
    38: Case("John Korba",417,"240243","000",extra="The entry does not establish an interpretable civilian work category."),
    40: Case("Michael B Korber",417,"200642","797",alignment="surname_given_only"),
    42: Case("Israel S Korenberg",417,"110942","161",occupation="Street or itinerant seller",image=171),
    43: Case("Joseph Korenberg",417,"141242","475",alignment="name_conflict"),
    46: Case("Robert Kormier",417,"120842","002",layout=RESERVE,alignment="name_conflict"),
}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("database","comparison","name-census"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions = build_exact_page(db,comparison=json.loads(args.comparison.read_text()),
            census=json.loads(args.name_census.read_text()),page=256,prefix=P,cases=CASES,reviewer=REVIEWER,
            access_date=DATE,started=args.started,completed=args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
