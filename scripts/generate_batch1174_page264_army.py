"""Adjudicate the exact Army comparisons and the single printed WAAC match."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, ARMY_RECORD_LENGTH, _card_context
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1174-p264-army-"
OUT = ROOT / "research/evidence-page264-army_batch-1174_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1174_page264_army.csv"
REVIEWER = "Before OSS: dated Army and WAAC entry categories, with unmatched fields held"
CASES = {
    5: Case("Thomas P Lambe",429,"010544","992",occupation="Student (Army entry category)",image=304),
    6: Case("Earl W Lambert",429,"081040","781",occupation="Motor vehicle mechanic or repair worker",image=175),
    7: Case("Elmo J Lambert",429,"040441","175",occupation="Salesperson",image=171),
    8: Case("George E Lambert",429,"220643","074",alignment="name_conflict"),
    13: Case("Richard H Lambert",429,"100942","677",alignment="name_conflict"),
    23: Case("Dominic J Lamonica",429,"271142","229",alignment="name_conflict",spacing_only=True),
    24: Case("Edward U Lamonica",429,"180642","095",occupation="Public-service inspector, not elsewhere classified",image=171,
             extra="The Army category does not name a government agency."),
    29: Case("Charles L Lancaster",430,"100842","583",alignment="name_conflict"),
    33: Case("Johnny L Lance",430,"200543","316",occupation="Farm hand, general farm",image=172),
    35: Case("Gene M Landerghini",430,"291043","180",occupation="Salesperson selling to consumers",image=171),
    38: Case("Joseph Landini",430,"260343","685",occupation="Welder or flame cutter",image=174),
    40: Case("George W Landrum",430,"061042","306",occupation="General farmer",image=172,
             extra="The category does not distinguish farm ownership, tenancy or paid employment."),
    44: Case("Marcel J Landry",430,"120543","736",occupation="Chauffeur or driver (bus, taxi, truck or tractor category)",image=174),
    45: Case("Raymond A Landry",430,"141242","641",occupation="Paper or pulp manufacturing worker",image=173),
}


def add_waac(db, bundle, decisions, scan, army_zip, started, completed):
    counters = ("source_page","bulk_file_sha256","include_waac_prefix","waac_printed_prefix_fields_considered",
                "waac_printed_prefix_name_agreements","waac_prefix_name_agreements","identity_candidates_total")
    if tuple(scan[k] for k in counters)!=(264,ARMY_BULK_SHA256,True,1,1,0,15):
        raise ValueError("Recheck the independently bounded page 264 WAAC comparison.")
    person, name, box, status, prior = db.execute("""
        SELECT p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=264 AND s.source_row_number=42
    """).fetchone()
    if (name,box,status,prior)!=("Charlotte S Landry",430,"not_started",0):
        raise ValueError("Recheck the printed Charlotte Landry row and its prior disposition.")
    cid, data = db.execute("""
        SELECT candidate_match_id,evidence_json FROM candidate_matches WHERE person_id=?
        AND match_assessment='unreviewed'
        AND json_extract(evidence_json,'$.identifier_comparison_basis')='waac_prefix_as_printed'
    """,(person,)).fetchone()
    hit=json.loads(data)
    if tuple(hit[k] for k in ("bulk_record_ordinal","army_entry_date_code","civilian_occupation_code","army_grade_code",
                             "private_identifier_agreement","identifier_shared_by_multiple_index_people","name_alignment"))!=(
                                 92816,"161242","137","AUX",True,False,"name_agrees"):
        raise ValueError("Recheck Charlotte Landry’s original Army card fields.")
    with ZipFile(army_zip) as archive, archive.open(archive.namelist()[0]) as stream:
        stream.seek((92816-1)*ARMY_RECORD_LENGTH)
        layout, _, _, occupation = _card_context(stream.read(ARMY_RECORD_LENGTH))
    if (layout,occupation)!=("enlistment","137"):
        raise ValueError("Recheck the enlistment layout for the separate WAAC case.")
    key=P+"42-category"
    role="Stenographer or typist"
    identity="The complete initialized name and the protected WAAC field as printed agree with the Army entry; the comparison does not supply the first OSS date."
    timing="The Women's Army Auxiliary Corps entry is dated December 16, 1942. This is a broad civilian category, not a named office, work interval, or proof of the immediate pre-OSS role."
    statement="Charlotte S. Landry's December 1942 Women's Army Auxiliary Corps entry records a civilian stenography or typing category."
    action="Box 430: obtain the signed work declaration, specifically the employer and dates, and compare the first OSS appointment with the earlier Auxiliary Corps entry."
    bundle["affiliations"].append(dict(key=key,person_id=person,role_title=role,occupation=role,relationship_type="unknown",
        date_precision="Recorded December 16, 1942; actual duration unknown",pre_oss_temporal_basis="temporal_relation_uncertain",
        identity_confidence="high_confidence",claim_confidence="medium",source_quality=A,
        publication_status="publish_qualified",research_notes=timing))
    bundle["claims"].append(dict(key=key+"-claim",person_id=person,affiliation_key=key,claim_type="occupation",
        claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,
        temporal_assessment=timing,source_quality=A,claim_confidence="medium",publication_status="publish_qualified",
        sources=[
            dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 264, row 42, Box 430"),
            dict(source_key=P+"army",locator_override="Women's Army Auxiliary Corps entry December 16, 1942; full field withheld"),
            dict(source_key=P+"tech",support_type="context_only"),
            dict(source_key=P+"codes",locator_override="PDF image 171; category 1-37"),
        ]))
    bundle["person_updates"].append(dict(person_id=person,identity_status="high_confidence",identity_evidence=identity,
        research_status="occupation_only_found",manual_review_required=True,archival_review_priority="medium",next_action=action))
    bundle["research_attempts"].append(dict(key=P+"attempt-42",person_id=person,source_adapter="manual_primary_source_review",
        attempt_number=1,started_at=started,completed_at=completed,query_text="Printed p. 264/42; Charlotte S. Landry; as-printed WAAC field, enlistment layout and civilian codebook.",
        query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=4,research_notes=identity+" "+timing,
        rejection_reasons="A combined stenography and typing category does not identify the employer or exact occupation.",next_action=action,
        research_agent_version=P+"v1"))
    decisions.append((cid,"accepted",identity))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census","waac-scan","army-zip"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,d=build_exact_page(db,comparison=json.loads(args.comparison.read_text()),
                             census=json.loads(args.name_census.read_text()),page=264,prefix=P,cases=CASES,
                             reviewer=REVIEWER,access_date=DATE,started=args.started,completed=args.completed)
        add_waac(db,b,d,json.loads(args.waac_scan.read_text()),args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,b["bundle_version"]) for cid,decision,note in d)
