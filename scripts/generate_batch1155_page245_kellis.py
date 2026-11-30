"""Preserve James Kellis's sourced pre-OSS Army and education chronology."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1155-p245-kellis-"
OUT = ROOT / "research/evidence-page245-kellis-opening_batch-1155_2026-11-30.json"
PERSON = "953ff305-9998-5465-b97b-b41fd4d63a56"
CORPS = "f6b07e7c-af44-5ebe-a457-b39e10a0a912"
ELIA = ("https://www.elia.org.gr/userfiles/pdf_archieve/"
        "1944%2010-144%20Date%20Estimated,%20OSS%20Missions,%20Chicago,%20Kellis,%20226-34-154.pdf")
CHAMBERS = "https://www.ossreborn.com/files/OSS%20Training%20Areas%20in%20the%20National%20Parks%20Chambers.pdf#page=365"
REVIEW = ("The index prints James G. Kellis and Capt. The original OSS mission report identifies "
          "Captain James G. L. Kellis, Air Corps, and Chambers independently links that distinctive name "
          "and grade to the same OSS mission. The index field is blank; exact-number confirmation was not possible.")
NEXT = ("Request the original Box 397 application and transfer orders for the exact Florida base and any intervening "
        "unit, and separate student history from any signed earlier civilian employment.")


def build(db):
    row = db.execute("""
        SELECT p.person_id,p.display_name,r.rank_raw,r.box_number,
               coalesce(r.serial_number_normalized,''),p.research_status
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=245 AND r.source_row_number=9
    """).fetchone()
    if row != (PERSON,"James G Kellis","Capt",397,"","not_started"):
        raise ValueError("Review the immutable Kellis index row and prior status.")
    fields = ("organization_id","canonical_name","historical_name","aliases_json","organization_type",
              "sector","city","state_or_region","country","active_dates","normalization_notes")
    org = dict(zip(fields,db.execute(f"SELECT {','.join(fields)} FROM organizations WHERE organization_id=?",(CORPS,)).fetchone()))
    org["aliases"] = json.loads(org.pop("aliases_json"))
    organizations = [dict(key=P+"corps",**org),
        dict(key=P+"college",canonical_name="St. Athanasse International College",
             historical_name="St. Athanasse International College",organization_type="educational institution",
             sector="academia_and_research",country="Egypt",
             normalization_notes="Spelling as printed in Chambers. Exact campus, dates and credential are not established.")]
    index,*_ = official()
    sources = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=245",locator="Printed p. 245, row 9, Box 397",
             archival_identifier="RG 226, Entry A1-224",rights_notes="Protected fields omitted."),
        source(P+"chambers",CHAMBERS,"OSS Training in the National Parks and Service Abroad in World War II",
               "John Whiteclay Chambers II","U.S. National Park Service; accessible mirror at OSS Reborn","2008",
               "Chapter 8, printed p. 354, PDF image 365; early education, Air Corps and fall 1942 OSS recruitment",B),
        dict(source(P+"mission",ELIA+"#page=7","OSS Chicago (Evros) Mission report","Office of Strategic Services",
                    "Hellenic Literary and Historical Archive (ELIA)","1944",
                    "PDF image 7, James G. L. Kellis signature block; archival locator in filename",A),
             archival_identifier="RG 226, 226-34-154"),
    ]
    entries = [
        ("air-corps","corps","Army Air Corps","Army Air Corps officer","military_assignment","1939",
         "Air Corps service from 1939; at an unnamed Florida air base in December 1941",
         "Kellis joined the Army Air Corps in 1939 and was posted at a Florida air base in December 1941, before OSS recruited him in fall 1942.",
         "Chambers sequences Air Corps service and the Florida posting before fall 1942 recruitment. The exact base, final unit and date of any transfer before OSS are not given."),
        ("student","college","St. Athanasse International College","Student","student",None,
         "Before joining the Army Air Corps in 1939; precise dates unknown",
         "Kellis studied at St. Athanasse International College in Egypt before joining the Army Air Corps.",
         "The National Park Service history places study before Army entry. No degree, exact dates or employment by the college are stated."),
    ]
    affiliations,claims=[],[]
    for tag,org,as_found,role,relationship,start,precision,claim,timing in entries:
        key=P+tag
        affiliations.append(dict(key=key,person_id=PERSON,organization_key=P+org,organization_name_as_found=as_found,
            role_title=role,occupation=role,relationship_type=relationship,start_date=start,date_precision=precision,
            pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",claim_confidence="high",
            source_quality=B,publication_status="published",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PERSON,affiliation_key=key,
            claim_type="other_pre_oss_affiliation",claim_text=claim,evidence_paraphrase=claim,identity_match_assessment=REVIEW,
            match_notes=REVIEW,temporal_assessment=timing,claim_confidence="high",source_quality=B,publication_status="published",
            sources=[dict(source_key=P+"chambers"),dict(source_key=P+"mission",support_type="context_only"),
                     dict(source_key=P+"index",support_type="context_only")]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: James Kellis",
        sources=[dict(s,access_date=DATE) for s in sources],organizations=organizations,affiliations=affiliations,claims=claims,
        person_updates=[dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=REVIEW,
                             research_status="needs_temporal_review",archival_review_priority="medium",
                             manual_review_required=True,next_action=NEXT)],
        research_attempts=[dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=DATE+"T13:28:30-05:00",completed_at=DATE+"T13:33:30-05:00",
            query_text="Printed p. 245, row 9, Box 397: James G. Kellis and James G. L. Kellis; NPS chronological account and signed OSS Chicago Mission report.",
            query_variant_type="official_chronology_and_original_mission_record",outcome="source_reviewed",
            sources_reviewed=3,rejection_reasons="No named civilian employer or exact immediately preceding Army unit is established.",
            research_notes=REVIEW,next_action=NEXT,research_agent_version=P+"v1")])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
