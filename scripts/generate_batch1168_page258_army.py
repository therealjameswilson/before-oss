"""Save the independently checked exact Army comparisons for printed page 258."""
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

P = "b1168-p258-army-"
OUT = ROOT / "research/evidence-page258-army_batch-1168_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1168_page258_army.csv"
REVIEWER = "Before OSS: page 258 Army occupational codebook review and series continuity"
CASES = {
    1: Case("Joseph A Kozesnik",418,"030842","003",occupation="Architect",image=170),
    7: Case("Earle R Kracht",419,"180144","992",occupation="Student category",image=304),
    10: Case("Clarence A Kraft",419,"150142","002",occupation="Actor or actress",image=170),
    11: Case("Robert J Kraft",419,"260243","992",occupation="Student category",image=304),
    12: Case("Benjamin W Krahel",419,"160441","874",
             occupation="Electroplating, galvanizing or related work",image=173),
    14: Case("Kenneth P Kraker",419,"101042","497",layout=RESERVE,occupation="Electrician",image=174,
             extra="The original index reads Kraker; a text rendering can insert an extra letter. The printed spelling is retained."),
    16: Case("Charles Kramer",419,"151242","992",layout=RESERVE,occupation="Student category",image=304),
    18: Case("Leroy P Kramer",419,"160544","517",alignment="name_conflict",spacing_only=True),
    19: Case("Roy W Kramer",419,"060542","775",layout=RESERVE,
             occupation="Drilling in mineral extraction or construction",image=175),
    24: Case("Edward M Krantz",419,"060243","101",occupation="Bookkeeper or cashier, except bank teller",image=171),
    26: Case("Gust C Kraras",419,"180942","226",occupation="Cook, except in a private household",image=172),
    30: Case("Harry J Kratochvil",419,"281242","678",occupation="Machine-shop or related work, not elsewhere classified",image=174),
    31: Case("Paul L Kraus",419,"011242","105",occupation="General office clerk",image=171,
             extra="The separately printed Paul L. Krauss has no matching field here; his filing is not assigned this category."),
    35: Case("Stanley Krauss",419,"221042","175",layout=RESERVE,occupation="Salesperson",image=171),
    37: Case("William F Krautwald",420,"100341","902",occupation="Automobile manufacturing work, not elsewhere classified",image=174),
    40: Case("Dan N Kreamer",420,"021242","992",layout=RESERVE,occupation="Student category",image=304),
    42: Case("David Krech",420,"281142","039",preserve_status="documented_prewar_employer_found",prior_attempts=1,
             extra="The exact field independently dates Army entry to late 1942. Both original Krech and documented Krechevsky alias rows already belong to this reviewed profile. The broad code is not an additional employer or a first OSS date."),
    45: Case("Joseph Kreczkowski",420,"170742","039",occupation="Professional work, not elsewhere classified",image=171),
}


def check_krech_alias(db):
    rows = db.execute("""
        SELECT s.source_row_number,p.person_id,s.last_name_raw,s.first_name_raw
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=258 AND s.source_row_number IN (42,44) ORDER BY 1
    """).fetchall()
    if [(r,n,f) for r,_,n,f in rows]!=[(42,"Krech","David"),(44,"Krechevsky","Isadore")] or rows[0][1]!=rows[1][1]:
        raise ValueError("Recheck the two original Krech and Krechevsky alias rows before adding an Army follow-up.")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("database","comparison","name-census"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        check_krech_alias(db)
        bundle,decisions=build_exact_page(db,comparison=json.loads(a.comparison.read_text()),
            census=json.loads(a.name_census.read_text()),page=258,prefix=P,cases=CASES,reviewer=REVIEWER,
            access_date=DATE,started=a.started,completed=a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"]) for cid,decision,note in decisions)
