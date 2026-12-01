"""Review the unique protected-field Army returns for printed page 262."""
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

P = "b1172-p262-army-"
OUT = ROOT / "research/evidence-page262-army_batch-1172_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1172_page262_army.csv"
REVIEWER = "Before OSS: page 262 Army review, supported occupational forms and mismatches"
CASES = {
    5: Case("George C Kypriotis",425,"310842","229",occupation="Kitchen worker, not elsewhere classified",image=172),
    8: Case("George W Kyte",425,"260842","992",occupation="Student category",image=304),
    9: Case("Lee A Laabs",426,"281142","160",
            extra="The compilation did not provide a securely decoded occupational label in this review."),
    11: Case("Vincent C Labarba",426,"031242","627",alignment="name_conflict",spacing_only=True),
    14: Case("Helios V H Labberton",426,"140341","781",occupation="Motor vehicle mechanic or repair worker",image=175),
    15: Case("Lowell F Lablue",426,"120243","101",alignment="name_conflict"),
    16: Case("Joseph H Labonte",426,"050342","819",occupation="Textile manufacturing work, not elsewhere classified",image=173),
    17: Case("Laurence W Labreck",426,"110243","295",alignment="name_conflict"),
    18: Case("Louis E Labreque",426,"020841","002",alignment="name_conflict"),
    19: Case("Louis D Labrie",426,"090343","502",alignment="name_conflict",spacing_only=True),
    23: Case("Leo L Lachance",426,"140142","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174),
    25: Case("Jacob F Lacher",426,"090743","992",occupation="Student category",image=304),
    27: Case("Jacob K Lacks",426,"270843","101",occupation="Bookkeeper or cashier, except bank cashier",image=171),
    28: Case("Edward L Lacomis",426,"220543","989",
             extra="The miscellaneous category supplies no particular trade, employer or duties."),
    30: Case("George W Lacouture",426,"230443","794",alignment="name_conflict"),
    39: Case("Richard J Ladue",426,"210443","137",alignment="name_conflict",spacing_only=True),
    43: Case("John J Lafferty",427,"100743","949",alignment="name_conflict"),
    46: Case("Harold Lafitte",427,"300940","999",
             extra="An unspecified Army code is not evidence of unemployment."),
}


def build(db, comparison, census, started, completed):
    return build_exact_page(db,comparison=comparison,census=census,page=262,prefix=P,cases=CASES,
                            reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle, decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                                  args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as fh:
        writer = csv.writer(fh,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
