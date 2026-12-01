"""Review dated Army categories and keep a cross-page shared field separate."""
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

P = "b1175-p265-army-"
OUT = ROOT / "research/evidence-page265-army_batch-1175_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1175_page265_army.csv"
REVIEWER = "Before OSS: bounded Army occupation and cross-page field adjudication"
CASES = {
    1: Case("Herman S Landwirth",430,"130742","580",alignment="name_conflict"),
    4: Case("Emil Lane",431,"300741","175",alignment="name_conflict"),
    8: Case("John L Lane",430,"170843","097",occupation="Manager or official, not elsewhere classified",image=171,
            extra="The category does not distinguish the type of establishment or managerial role."),
    13: Case("Thomas I Lane",430,"301145","345",alignment="name_conflict"),
    19: Case("Robert P Lang",431,"140443","023",occupation="Librarian",image=171),
    21: Case("William Lang",431,"281042","073",occupation="Wholesale manager",image=171),
    25: Case("Matthew Langdon",431,"240940","316",occupation="Farm hand, general farm",image=172),
    26: Case("Leroy C Lange",431,"030643","992",alignment="name_conflict",spacing_only=True),
    28: Case("Richard J Langelier",431,"180543","736",occupation="Chauffeur or driver (bus, taxi, truck or tractor category)",image=174),
    29: Case("William J Langenheim",431,"151042","306",alignment="name_conflict"),
    30: Case("Bertrand W Langer",431,"280743","992",occupation="Student (Army entry category)",image=304),
    34: Case("Clinton Langhead",431,"051043","001",alignment="name_conflict",shared_field=True),
    37: Case("Jerome I Langson",431,"110844","949",alignment="name_conflict"),
    38: Case("Jim Langston",431,"280842","736",occupation="Chauffeur or driver (bus, taxi, truck or tractor category)",image=174),
    43: Case("James J Lanigan",432,"150842","209",layout=RESERVE,occupation="Other domestic work in a private household",image=172),
}


def build(db, comparison, census, started, completed):
    b,d=build_exact_page(db,comparison=comparison,census=census,page=265,prefix=P,cases=CASES,
                         reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    group="p265-p267-clinton-langhead-laughead-b619"
    pair=db.execute("""
        SELECT s.source_page,s.source_row_number,p.person_id,p.display_name,p.possible_duplicate_group
        FROM source_records s JOIN source_records original
          ON s.serial_number_normalized=original.serial_number_normalized
        JOIN person_source_links l ON s.source_record_id=l.source_record_id
        JOIN person_entities p USING (person_id)
        WHERE original.source_page=265 AND original.source_row_number=34 ORDER BY 1,2
    """).fetchall()
    if [(page,row,name,g) for page,row,_,name,g in pair] != [
        (265,34,"Clinton Langhead",group), (267,46,"Clinton B Laughead Jr.",group)
    ] or pair[0][2]==pair[1][2]:
        raise ValueError("Recheck the two distinct printed Clinton filings.")
    p=pair[0][2]
    candidate,army_name=db.execute("""
        SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
        FROM candidate_matches WHERE person_id=? AND match_assessment='unreviewed'
        AND json_extract(evidence_json,'$.identifier_shared_by_multiple_index_people')=1
    """,(p,)).fetchone()
    if army_name!="LAUGHEAD CLINTON B JR":
        raise ValueError("Recheck the Army name for the shared-field pair.")
    identity="The exact field is shared with the separately indexed Clinton B. Laughead Jr. The Army name has that spelling, middle initial and suffix, not the printed Langhead form. Neither a work category nor a date is transferred to this row."
    action="Box 431: inspect both original dossiers and the signed first appointment. Retain both printed rows and do not merge without corroborating identity evidence."
    update,=[a for a in b["person_updates"] if a["person_id"]==p]
    update.update(identity_status="conflicting",identity_evidence=identity,research_status="conflicting_sources",
                  next_action=action,archival_review_priority="high")
    attempt,=[a for a in b["research_attempts"] if a["person_id"]==p]
    attempt.update(research_notes=identity,rejection_reasons=identity,next_action=action)
    return b,[(cid,"rejected",identity) if cid==candidate else (cid,decision,note) for cid,decision,note in d]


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
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"]) for cid,decision,note in decisions)
