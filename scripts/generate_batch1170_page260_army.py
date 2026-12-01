"""Review the page 260 Army records; retain the two-return field as unresolved."""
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

P = "b1170-p260-army-"
OUT = ROOT / "research/evidence-page260-army_batch-1170_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1170_page260_army.csv"
REVIEWER = "Before OSS: page 260 Army protected comparison, codebook, and multi-return review"
CASES = {
    2: Case("George A Kruger",422,"021242","678",alignment="name_conflict"),
    6: Case("John H Kruse Jr.",422,"121142","476",layout=RESERVE,occupation="Toolmaking or die sinking and setting",image=173),
    12: Case("Joseph Kubachka",423,"290343","992",occupation="Student category",image=304,
             extra="The separate Kubuchka filing is not matched or given this category by surname resemblance."),
    15: Case("Otto C Kube",423,"040542","635",occupation="Upholsterer",image=173),
    16: Case("Milton J Kubena",423,"010146","499",
             extra="The 1946 Army entry is postwar; it cannot date the first OSS role or substantiate pre-OSS work."),
    24: Case("Nicholas S Kudlek",423,"260543","105",occupation="General office clerk",image=171),
    25: Case("Warren W Kuehl",423,"081040","999",
             extra="The unspecified category is not evidence that he had no earlier employer or job."),
    26: Case("Chang H Kuei",423,"190443","205",alignment="name_conflict",
             extra="Do not treat a differently aligned Army name as a verified Chinese-name transliteration."),
    27: Case("Ernest Kuenzli",423,"141245","010",
             extra="The December 1945 entry postdates the OSS dissolution and does not show earlier employment or posting."),
    31: Case("Hubert R Kuhn",423,"020643","992",occupation="Student category",image=304),
    34: Case("John H Kuhr Jr.",423,"241041","803",occupation="Beverage production work",image=173),
    37: Case("Walter J Kulak",423,"120143","480",occupation="Tinsmith, coppersmith or sheet metal worker",image=174),
    38: Case("Chester F Kulesa",423,"070743","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174),
    40: Case("Stanley J Kulik",423,"290942","659",occupation="Leather manufacturing work",image=173),
    42: Case("John F Kull",423,"131243","503",occupation="Aircraft construction work, not elsewhere classified",image=174),
    45: Case("Charles A Kump",423,"301142","678",occupation="Machine shop or related work, not elsewhere classified",image=174),
}


def build(db, comparison, census, started, completed):
    item, = [v for v in comparison["rows"] if v["page"]==260 and v["row"]==4]
    names=[(h["name_alignment"],h["name_conflict_class"],h["army_entry_date_code"]) for h in item["matches"]]
    if item["shared_identifier"] or item["comparison_basis"]!="exact_eight_digit" or sorted(names)!=[
        ("name_agrees","not_a_name_conflict","210242"),("name_conflict","substantive_name_difference","090144")
    ]:
        raise ValueError("Recheck the two Army returns for printed row 260/4.")
    b, decisions = build_exact_page(db,comparison=dict(comparison,rows=[v for v in comparison["rows"] if v is not item]),
                                    census=census,page=260,prefix=P,cases=CASES,reviewer=REVIEWER,
                                    access_date=DATE,started=started,completed=completed)
    pid,name,box,prior,status,src=db.execute("""
        SELECT p.person_id,p.display_name,s.box_number,p.research_attempt_number,p.research_status,s.source_record_id
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=260 AND s.source_row_number=4
    """).fetchone()
    if (pid,name,box,prior,status,src)!=(item["person_id"],"George S Kruly",422,0,"not_started",item["source_record_id"]):
        raise ValueError("Recheck the printed Kruly row.")
    counts=census["counts_by_printed_row"]["4"]
    if counts!={"middle_agrees":1}:
        raise ValueError("Recheck the literal Kruly name comparison.")
    note="One Army return agrees with the initialized name; a second under the same field has a substantively different name. This is not a unique exact match, and no dated occupation or posting is transferred from either return."
    action="Box 422: distinguish both Army returns using signed enlistment, career and OSS appointment records."
    for h in item["matches"]:
        cid, = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,src,h["record_ordinal"])).fetchone()
        decision="plausible" if h["name_alignment"]=="name_agrees" else "rejected"
        decisions.append((cid,decision,note))
    b["person_updates"].append(dict(person_id=pid,identity_status="conflicting",identity_evidence=note,
        research_status="conflicting_sources",manual_review_required=True,archival_review_priority="high",next_action=action))
    b["research_attempts"].append(dict(key=P+"attempt-4",person_id=pid,source_adapter="manual_primary_source_review",
        attempt_number=1,started_at=started,completed_at=completed,query_text="Printed page 260/4: George S. Kruly; checked index, exact Army and literal namesake census.",
        query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=3,
        research_notes=note,rejection_reasons="Two different literal names share an Army field across the returns.",
        next_action=action,research_agent_version=P+"v1"))
    return b, decisions


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,d=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerows(("candidate_match",cid,decision,note,REVIEWER,b["bundle_version"]) for cid,decision,note in d)
