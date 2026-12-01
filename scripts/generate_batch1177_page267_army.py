"""Review page 267 Army findings without double-counting repeat filings."""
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

P = "b1177-p267-army-"
OUT = ROOT / "research/evidence-page267-army_batch-1177_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1177_page267_army.csv"
REVIEWER = "Before OSS: exact Army record review, repeated original filings and shared-field exclusions"
DUPLICATE = "p267-reynold-w-larson-b619"
CLINTON = "p265-p267-clinton-langhead-laughead-b619"
CASES = {
    3: Case("Raymond W Larson",434,"301042","831",layout=RESERVE,occupation="Sawmill work, not elsewhere classified",image=173),
    4: Case("Reynold W Larson",433,"300642","736",layout=RESERVE,occupation="Chauffeur or driver (bus, taxi, truck or tractor)",image=174),
    5: Case("Reynold W Larson",434,"300642","736",layout=RESERVE,occupation="Chauffeur or driver (bus, taxi, truck or tractor)",image=174),
    6: Case("Robert M Larson",434,"010344","781",alignment="surname_given_only"),
    17: Case("Frank A Lashner",434,"070542","284",alignment="name_conflict"),
    18: Case("John J Lasko",434,"110543","022",occupation="Lawyer or judge",image=171),
    26: Case("Sebastian Lastrina",434,"301142","695",occupation="Inter-industry metalworking occupations, not elsewhere classified",image=174),
    27: Case("Chester Laszczych",434,"230443","478",occupation="Machine shop or related work, not elsewhere classified",image=174),
    34: Case("Joseph Latini",435,"121242","000",alignment="name_conflict"),
    36: Case("Conrad F Latour",435,"160243","992",occupation="Student (Army entry category)",image=304),
    38: Case("James A Laubs",435,"080443","992",occupation="Student (Army entry category)",image=304),
    40: Case("Anthony N Laudani",435,"080343","999",
             extra="This code does not establish whether he was employed or unemployed or who employed him."),
    41: Case("Joseph R Laudato",435,"241142","678",occupation="Machine shop or related work, not elsewhere classified",image=174),
    44: Case("Floyd E Lauderdale",435,"281242","157",occupation="Insurance salesperson",image=171),
    46: Case("Clinton B Laughead Jr.",435,"051043","001",shared_field=True),
}


def build(db,comparison,census,started,completed):
    bundle,decisions=build_exact_page(db,comparison=comparison,census=census,page=267,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    rows={e["row"]:e for e in comparison["rows"] if e["page"]==267}
    pair=db.execute("""
        SELECT p.person_id,p.possible_duplicate_group,l.link_status,s.serial_number_normalized
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=267 AND s.source_row_number IN (4,5)
        ORDER BY s.source_row_number
    """).fetchall()
    if len(pair)!=2 or pair[0]!=pair[1] or pair[0][1:3]!=(DUPLICATE,"high_confidence") or not pair[0][3]:
        raise ValueError("Recheck both original Reynold Larson filings and their established linkage.")
    if rows[4]["source_record_id"]==rows[5]["source_record_id"] or rows[4]["matches"]!=rows[5]["matches"]:
        raise ValueError("Expected distinct source rows corroborated by one Army record.")
    person=pair[0][0]
    first,second=[u for u in bundle["person_updates"] if u["person_id"]==person]
    note="Both printed Reynold W. Larson entries, in Boxes 433 and 434, share the literal name, grade and exact protected field. Both original rows stay linked to one entity, and the Army comparison supplies one occupation observation, not two."
    action="Boxes 433 and 434: retain both dossiers and trace the signed date and actual driving employer; no specific vehicle, employer or duration follows from the category."
    first.update(identity_evidence=note,next_action=action)
    bundle["person_updates"].remove(second)
    bundle["affiliations"]=[a for a in bundle["affiliations"] if a["key"]!=P+"5-category"]
    kept,discarded=[c for c in bundle["claims"] if c["person_id"]==person]
    kept.update(identity_match_assessment=note,match_notes=note)
    kept["sources"][0]["locator_override"]="Printed p. 267, rows 4–5, Boxes 433 and 434"
    bundle["claims"].remove(discarded)
    kept_attempt,discarded_attempt=[a for a in bundle["research_attempts"] if a["person_id"]==person]
    kept_attempt.update(query_text="Printed p. 267/4–5: Reynold W. Larson; two index rows, one linked person and one Army Reserve record.",
                        research_notes=note,next_action=action)
    bundle["research_attempts"].remove(discarded_attempt)

    linked=db.execute("SELECT person_id,display_name FROM person_entities WHERE possible_duplicate_group=?",
                      (CLINTON,)).fetchall()
    if set(name for _,name in linked)!={"Clinton B Laughead Jr.","Clinton Langhead"} or len(linked)!=2:
        raise ValueError("Recheck both distinct Clinton index entities before comparison.")
    id46=rows[46]["person_id"]
    u,=[u for u in bundle["person_updates"] if u["person_id"]==id46]
    note="The Army card agrees with the Laughead name and printed middle initial, but the protected field is also printed for Clinton Langhead. The original boxes differ; assigning the Army record to either filing or merging them requires independent corroboration."
    action="Boxes 431 and 435: compare the original signed folders and suffixes; do not assign the accounting category or federal employment to either profile yet."
    u.update(research_status="conflicting_sources",identity_status="conflicting",identity_evidence=note,
             archival_review_priority="high",next_action=action)
    a,=[a for a in bundle["research_attempts"] if a["person_id"]==id46]
    a.update(research_notes=note,rejection_reasons=note,next_action=action)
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
