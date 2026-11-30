"""Adjudicate all exact Army-field candidates on printed page 257."""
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

P = "b1167-p257-army-"
OUT = ROOT / "research/evidence-page257-army_batch-1167_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1167_page257_army.csv"
REVIEWER = "Before OSS: verified layout, Army civilian categories and page 257 ambiguity review"
CASES = {
    1: Case("Paul Kornbaum",417,"121242","583",layout=RESERVE,alignment="name_conflict"),
    2: Case("Curt Kornblau",417,"160243","134",occupation="Shipping or receiving clerk",image=171),
    6: Case("Lawrence Korpita",417,"250442","101",occupation="Bookkeeper or cashier, except bank teller",image=171,
            extra="Only the first printed Korpita row supplies this field. The adjacent unnumbered row is unresolved and remains separate."),
    8: Case("Joseph A Korz",417,"170942","478",layout=RESERVE,
            occupation="Machine-shop or related work, not elsewhere classified",image=174),
    10: Case("Andrew M Kosage",417,"210842","001",layout=RESERVE,occupation="Accountant or auditor",image=170),
    16: Case("Huey L Kostanick",418,"050543","039",preserve_status="completed",prior_attempts=1,
             extra="The University of California memorial places his Army entry after the first civilian OSS appointment, before a return to OSS. The Army occupational category is not asserted as prior to his first appointment."),
    18: Case("Rudolf J Kostelecky",418,"070143","475",occupation="Machinist",image=173),
    19: Case("Stephen A Kostick",418,"030642","137",alignment="surname_given_only"),
    20: Case("Edward Kostrevic",418,"260143","703",occupation="Aircraft construction work, not elsewhere classified",image=174),
    22: Case("John Kotula",418,"291242","727",occupation="Construction or maintenance painter",image=174),
    23: Case("John Kotzer",418,"160142","261",occupation="Guard or watchman, except crossing watchman",image=172),
    24: Case("Fred H Kouka",418,"061142","048",layout=RESERVE,occupation="Draftsperson",image=171),
    25: Case("Theodore N Koukos",418,"090343","118",occupation="General industry clerk",image=171),
    26: Case("Dennis N Kountouris",418,"110143","229",shared_field=True,
             extra="The alternate Dennis N. Countouris filing is in Box 148, printed p. 95. Both are preserved and cross-referenced, not merged."),
    27: Case("Mike G Kountouris",418,"060642","226",occupation="Cook, except in a private household",image=172),
    29: Case("John Koury",418,"080142","175",occupation="Salesperson",image=171),
    30: Case("John M Koutelis",418,"161142","226",occupation="Cook, except in a private household",image=172),
    35: Case("Peter A Kovacs",418,"160343","180",occupation="Salesperson selling to consumers",image=171),
    36: Case("Henry Koval",418,"060743","992",occupation="Student category",image=304),
    38: Case("Albert S Kovalchik",418,"260641","401",occupation="Baker",image=173),
    39: Case("Michael Kovalick",418,"250242","721",occupation="Mining or mining-machine operation",image=174),
    42: Case("Samuel Kowalchik",418,"190542","773",occupation="Crane, derrick, hoist or shovel operator",image=175),
    44: Case("Charlie Koy",418,"020442","758",
             occupation="Meat cutter, except in slaughterhouses or packing houses",image=174),
}


def verify_shared_filing(db):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,p.display_name,s.box_number,p.possible_duplicate_group
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.serial_number_normalized=(SELECT serial_number_normalized FROM source_records
             WHERE source_page=257 AND source_row_number=26) ORDER BY 1,2
    """).fetchall()
    if [r[:4] for r in rows]!=[(95,16,"Dennis N Countouris",148),(257,26,"Dennis N Kountouris",418)] or (
        not rows[0][4] or rows[0][4]!=rows[1][4]
    ):
        raise ValueError("Recheck both shared-field index filings without exposing the field.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("database","comparison","name-census"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        verify_shared_filing(db)
        bundle,decisions=build_exact_page(db,comparison=json.loads(a.comparison.read_text()),
            census=json.loads(a.name_census.read_text()),page=257,prefix=P,cases=CASES,reviewer=REVIEWER,
            access_date=DATE,started=a.started,completed=a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"]) for cid,decision,note in decisions)
