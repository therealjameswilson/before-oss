"""Record three uniquely corroborated page 247 Army occupation observations."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1157-p247-opening-"
OUT = ROOT / "research/evidence-page247-opening_batch-1157_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1157_page247_opening.csv"
REVIEWER = "Before OSS evidence review: page 247 dated Army categories"
CASES = {
    17: ("George N Keramas",400,"180243","229",172,"Kitchen worker in a hotel, restaurant, railroad, steamship or related establishment, not elsewhere classified",
         "Exact and variant given/surname discovery, institutional and wartime search, early hospitality discovery",
         "Find the establishment behind the category in Box 400 and an independently dated first OSS assignment. Do not assume a restaurant rather than one of the other listed workplaces."),
    21: ("Jean J Kerherve",401,"270242","736",174,"Chauffeur or bus, taxi, truck, or tractor driver",
         "Exact Kerherve/Kérhervé, historical French archival discovery and wartime transportation discovery",
         "Find the signed occupation and work dates in Box 401 before choosing a vehicle, company, type of driving, or country of work."),
    43: ("Hans T Kessler",402,"060242","002",170,"Actor",
         "Exact initialized name and expanded search hypotheses; dated film/theater credits, Army and wartime discovery",
         "Identify an attributable theatrical or film credit or signed contract in Box 402. Do not attach a studio, troupe or career of a namesake."),
}


def build(db, comparison, census):
    expected=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=expected or (
        census["payload_sha256"],census["army_records_audited"])!=expected or census["source_page"]!=247:
        raise ValueError("Use the pinned page 247 comparisons and corrected name census.")
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==247}
    index,army,tech,codes=official()
    sources=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=247",
             locator="Printed p. 247, Boxes 400–402; protected fields not reproduced"),
        dict(army,key=P+"army",locator="Dated Army civilian entries, 1942–1943; protected fields omitted"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, Army date, Reserve layout and civilian occupation field"),
        dict(codes,key=P+"codes",locator="PDF images 170, 172, 174; civilian categories 0-02, 2-29, 7-36"),
    ]
    affiliations,claims,updates,attempts,decisions=[],[],[],[],[]
    for number,(name,box,raw,code,image,title,query,action) in CASES.items():
        item=rows[number]
        hit,=item["matches"]
        if (item["comparison_basis"],item["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
            hit["civilian_occupation_code"],hit["private_card_context"]["layout"],census["counts_by_printed_row"][str(number)]) != (
                "exact_eight_digit",False,"name_agrees",raw,code,"enlistment",{"middle_agrees":1}
        ):
            raise ValueError(f"Recheck pinned Army evidence for printed row {number}.")
        src,pid,display,actual_box,status=db.execute("""
            SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,p.research_status
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE r.source_page=247 AND r.source_row_number=?
        """,(number,)).fetchone()
        if (src,pid,display,actual_box,status)!=(item["source_record_id"],item["person_id"],name,box,"not_started"):
            raise ValueError(f"Indexed row or prior state changed for {number}.")
        candidate,=db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            AND json_extract(evidence_json,'$.private_identifier_agreement')=1
        """,(pid,src,hit["record_ordinal"])).fetchone()
        note="The exact nonshared field and initialized name agree. The pinned Army census has only one given-name and surname hit."
        day=historical_entry_date(raw)
        earlier=day<"1942-06-13"
        confidence="high" if earlier else "medium"
        visibility="published" if earlier else "publish_qualified"
        timing=("The dated Army entry precedes the formal creation of OSS." if earlier else
                "This Army entry is dated after OSS was formed, and the individual’s first OSS date is unverified.")
        timing+=" The category does not identify a specific employer, duration or final civilian job."
        key=P+f"{number}-occupation"
        statement=f"The Army entry dated {day} records the civilian category: {title.lower()}."
        affiliations.append(dict(key=key,person_id=pid,role_title=title,occupation=title,relationship_type="unknown",
            date_precision=f"Recorded {day}; duration unknown",
            pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
            identity_confidence="high_confidence",claim_confidence=confidence,source_quality=A,
            publication_status=visibility,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",
            claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=note,match_notes=note,
            temporal_assessment=timing,claim_confidence=confidence,source_quality=A,publication_status=visibility,sources=[
                dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 247, row {number}, Box {box}"),
                dict(source_key=P+"army",locator_override=f"Dated Army record, {day}"),
                dict(source_key=P+"tech",support_type="context_only"),
                dict(source_key=P+"codes",locator_override=f"PDF image {image}, historical category {code[0]}-{code[1:]}"),
            ]))
        updates.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=note,
            research_status="occupation_only_found",manual_review_required=True,archival_review_priority="medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{number}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=DATE+"T14:21:30-05:00",completed_at=DATE+"T14:24:10-05:00",
            query_text=f"Printed p. 247/{number}, Box {box}: {name}; pinned Army dataset and codebook; {query}.",
            query_variant_type="exact_field_and_dated_occupation",outcome="source_reviewed",sources_reviewed=4,
            research_notes=note+" "+timing,rejection_reasons="No separately attributable named employer was established.",
            next_action=action,research_agent_version=P+"v1"))
        decisions.append((candidate,note))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(s,access_date=DATE) for s in sources],
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,"accepted",reason,REVIEWER,bundle["bundle_version"]) for cid,reason in decisions)
