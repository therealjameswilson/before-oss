"""Save the Smithsonian and CIA evidence for Robert A. Koke."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result

P = "b1165-p255-opening-"
OUT = ROOT / "research/evidence-page255-opening_batch-1165_2026-11-30.json"
REVIEWER = "Before OSS evidence review: Robert A. Koke’s production work and Kuta Beach Hotel"
PID = "3ee4c865-38ef-596d-9cf0-0e68e8252e40"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    row = db.execute("""
        SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,s.rank_raw,s.box_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=255 AND s.source_row_number=35
    """).fetchone()
    if row != (PID,"Robert A Koke","not_started",0,"Maj",415):
        raise ValueError("Recheck the printed Robert Koke filing.")
    idx,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=255",
             archival_identifier="RG 226, Entry A1-224, Box 415",locator="Printed p. 255, row 35; protected field not used"),
        dict(source(P+"smithsonian","https://sirismm.si.edu/EADpdfs/FSA.A2019.05.pdf#page=4",
                    "Robert and Louise Koke Collection","Sadie Ouzts and Ryan Murray",
                    "Smithsonian National Museum of Asian Art Archives",None,
                    "PDF image 4, biography; images 9–10, financial series and hotel brochure",B),archival_identifier="FSA.A2019.05"),
        source(P+"smithsonian-blog","https://asia-archive.si.edu/the-kokes-in-bali-and-beyond/",
               "The Kokes in Bali and Beyond",None,"Smithsonian National Museum of Asian Art","2021-01-25",
               "Collection intern’s summary based on correspondence, documents and images",B),
        source(P+"rust","https://www.cia.gov/resources/csi/static/Transitioning-into-CIA.pdf#page=9",
               "Operation ICEBERG: Transitioning into CIA: The Strategic Services Unit in Indonesia","William J. Rust",
               "CIA Center for the Study of Intelligence","2016",
               "PDF image 9; identifies Maj. Robert A. Koke and his earlier UCLA, motion-picture and hotel work",C),
    ]
    known = {
        "mgm":("f40d460a-3c35-5d71-91f1-b2b1c5ea53bd","Metro-Goldwyn-Mayer"),
        "ucla":("bc75e59c-1f1e-5523-a553-f33cc0e88e44","University of California, Los Angeles"),
        "army":("28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in known.items()]
    orgs.append(dict(key=P+"hotel",canonical_name="Kuta Beach Hotel",historical_name="Kuta Beach Hotel",
        organization_type="hotel",sector="business_and_industry",city="Kuta",state_or_region="Bali",country="Indonesia",
        normalization_notes="A historical hotel run by the Kokes and Muriel Pearson in the Netherlands East Indies. No link to a modern hotel with the same name is implied."))
    identity = ("The index and William J. Rust’s archival study agree on Robert A. Koke and the rank of major. The Smithsonian "
                "collection independently corroborates the same film, hotel and wartime career. The printed protected field is not needed.")
    action = ("Box 415: find initial Army and OSS orders, the exact dates of the hotel’s opening and closure and any dated "
              "MGM or tennis employment records. Keep the 1936/1937 narrative difference visible.")
    records = [
        result("hotel","Kuta Beach Hotel","Co-owner and hotel operator","self_employment","high",B,
            "Mid-to-late 1930s through 1941; sources differ on Bali arrival year","documented_prewar",
            "Robert and Louise Koke operated Kuta Beach Hotel in Bali with Muriel Pearson before they fled the island in 1941.",
            "The finding aid gives 1936 for arrival, whereas the Smithsonian article gives 1937. The precise opening year and day remain open. "
            "The finding aid places Army intelligence service shortly after departure; no intervening employer has been established.",
            ("smithsonian","rust"),("smithsonian-blog",),end="1941",last=True,location=("Kuta","Bali","Indonesia")),
        result("mgm","MGM","Production department worker","employment","high",B,
            "Early 1930s, before leaving for Asia in 1935","documented_prewar",
            "Koke worked in MGM’s production department before moving to Asia.",
            "The Smithsonian specifies the department; Rust independently names MGM. Later business transactions with the studio are not counted as continued payroll employment.",
            ("smithsonian","rust"),("smithsonian-blog",),field="named"),
        result("ucla","UCLA","University student","student","high",C,
            "Before the war; no attendance dates or degree established","documented_prewar",
            "The CIA-published historical study reports that Koke attended UCLA.",
            "Earlier university attendance is separate from employment; the study does not give an earned degree or attendance dates.",
            ("rust",)),
        result("army","US Army Intelligence","Army intelligence officer","military_assignment","medium",B,
            "Joined after leaving Bali in 1941; exact assignment and transfer dates unresolved","temporal_relation_uncertain",
            "The Smithsonian finding aid records that Koke entered U.S. Army intelligence shortly after leaving Bali.",
            "The sources identify subsequent wartime OSS duties. They do not date the formal Army-to-OSS transition or show that his training post preceded that transition.",
            ("smithsonian",),("rust",)),
    ]
    affiliations, claims = [], []
    for j,d in enumerate(records,1):
        key=P+str(j)
        city,region,country=d["location"]
        pub="published" if d["grade"]=="high" else "publish_qualified"
        affiliations.append(dict(key=key,person_id=PID,organization_key=P+d["org"],organization_name_as_found=d["as_found"],
            employer_name_status=d["field"],role_title=d["role"],relationship_type=d["kind"],end_date=d["end"],date_precision=d["precision"],
            city=city,state_or_region=region,country=country,last_civilian_pre_service=d["last"],
            pre_oss_temporal_basis=d["basis"],identity_confidence="high_confidence",claim_confidence=d["grade"],
            source_quality=d["quality"],publication_status=pub,research_notes=d["timing"]))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,
            claim_type="last_civilian_pre_service" if d["last"] else "other_pre_oss_affiliation",
            claim_text=d["statement"],evidence_paraphrase=d["statement"],identity_match_assessment=identity,match_notes=identity,
            temporal_assessment=d["timing"],source_quality=d["quality"],claim_confidence=d["grade"],publication_status=pub,
            sources=[dict(source_key=P+k) for k in d["support"]]+[dict(source_key=P+k,support_type="context_only") for k in d["context"]]))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
        affiliations=affiliations,claims=claims,person_updates=[dict(person_id=PID,identity_status="high_confidence",
            identity_evidence=identity,name_variants=["Bob Koke","Robert Koke"],research_status="verified_employer_found",
            manual_review_required=True,archival_review_priority="medium",next_action=action)],
        research_attempts=[dict(key=P+"attempt",person_id=PID,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text="Robert A., Robert and Bob Koke; Smithsonian collection, hotel and MGM work, CIA intelligence history.",
            query_variant_type="archival_findings_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(docs),research_notes=identity,
            rejection_reasons="Prewar schooling is not an employer, and no effective-day or sequence claim is made for the first wartime assignment.",
            next_action=action,research_agent_version=P+"v1")])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
