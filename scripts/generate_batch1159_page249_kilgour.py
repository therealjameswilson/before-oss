"""Record Frederick Gridley Kilgour's last documented civilian employer."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1159-p249-kilgour-"
OUT = ROOT / "research/evidence-page249-kilgour_batch-1159_2026-11-30.json"
PERSON = "5d7e7ac1-cc7f-5ed5-970c-15163b8c6dc0"
LIBRARY = "15875945-ab0c-577c-8674-8295cae4a59b"
CAREER = "https://library.oclc.org/digital/api/collection/p15003coll77/id/488/download#page=3"
RELEASE = "https://librarytechnology.org/document/12129"
LAT = "https://www.latimes.com/archives/la-xpm-2006-aug-06-me-kilgour6-story.html"
IND = "https://www.the-independent.com/news/obituaries/frederick-g-kilgour-427699.html"


def build(db, started, completed):
    row, = db.execute("""
        SELECT l.person_id,p.display_name,p.research_status,r.rank_raw,r.box_number
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=249 AND r.source_row_number=8
    """).fetchall()
    if row!=(PERSON,"Frederick G Kilgour","not_started","Lt",404):
        raise ValueError("Indexed person, grade or prior status changed.")
    fields=("organization_id","canonical_name","historical_name","aliases_json","organization_type",
            "sector","city","state_or_region","country","active_dates","normalization_notes")
    org_row, = db.execute(f"SELECT {','.join(fields)} FROM organizations WHERE organization_id=?",(LIBRARY,)).fetchall()
    if org_row[1]!="Harvard College Library":
        raise ValueError("Recheck the specific historical employer entity.")
    org=dict(zip(fields,org_row))
    org["aliases"]=json.loads(org.pop("aliases_json"))
    org["key"]=P+"library"
    index, *_ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=249",locator="Printed p. 249, row 8, Box 404; rank as printed"),
        source(P+"career",CAREER,"Celebration of the 90th Birthday of Frederick G. Kilgour",None,
               "OCLC Archives / University of North Carolina at Chapel Hill","2004-01-06",
               "PDF image 3, career chronology: Harvard College Library 1935–1942, OSS 1942–1945, USNR lieutenant",B),
        source(P+"release",RELEASE,"Frederick G. Kilgour, founder of OCLC, dies at 92","OCLC",
               "Library Technology Guides, republication of OCLC release","2006-08-01","Career paragraphs: Harvard library appointment after graduation and 1942 wartime work",B),
        source(P+"lat",LAT,"Fred Kilgour, 92; Developed International Library Network",None,"Los Angeles Times","2006-08-06",
               "Career paragraphs on Harvard library employment and government work starting in 1942",C),
        source(P+"ind",IND,"Frederick G. Kilgour",None,"The Independent",None,
               "Early-career paragraph on Harvard library employment before wartime Navy service",C),
    ]
    identity=("The OCLC career chronology names Frederick Gridley Kilgour, shows OSS service, and identifies him as a U.S. Naval Reserve lieutenant. "
              "Those independent markers agree with the distinctive initialized name, OSS filing, and rank on page 249.")
    timing=("The OCLC chronology dates Harvard College Library employment to 1935–1942 and OSS to 1942–1945. "
            "Obituaries place library employment before federal wartime work in 1942. This supports the last documented civilian employer. "
            "The IDC and OSS chronology overlaps at year precision, and the sources differ in dating the Naval Reserve relationship. "
            "It does not establish the exact organization he transferred from on his first OSS orders.")
    note=("The OCLC chronology and press release document a library job in addition to its Harvard degree record. "
          "The two OCLC publications share institutional provenance. The Los Angeles Times and Independent accounts corroborate the prewar library employment.")
    action=("Consult Box 404 and original appointment or transfer papers for monthly dates and the exact relationship among the library departure, "
            "Naval Reserve commission, Interdepartmental Committee for the Acquisition of Foreign Publications, and initial OSS position.")
    key=P+"last-civilian"
    claim="Frederick G. Kilgour worked at the Harvard College Library from 1935 to 1942 before his documented wartime government work."
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: Kilgour civilian work and wartime chronology",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=[org],
        affiliations=[dict(key=key,person_id=PERSON,organization_key=org["key"],organization_name_as_found="Harvard College Library",
            role_title="Assistant to the director",occupation="Academic librarian",relationship_type="employment",
            start_date="1935",end_date="1942",date_precision="Years only",last_civilian_pre_service=True,
            pre_oss_temporal_basis="strongly_date_bounded",identity_confidence="high_confidence",claim_confidence="high",
            source_quality=B,publication_status="published",research_notes=timing)],
        claims=[dict(key=key+"-claim",person_id=PERSON,affiliation_key=key,claim_type="last_civilian_pre_service",
            claim_text=claim,evidence_paraphrase=claim,identity_match_assessment=identity,match_notes=note,temporal_assessment=timing,
            claim_confidence="high",source_quality=B,publication_status="published",sources=[
                dict(source_key=P+"index",support_type="context_only"),dict(source_key=P+"career"),
                dict(source_key=P+"release"),dict(source_key=P+"lat"),dict(source_key=P+"ind")])],
        person_updates=[dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=identity,
            research_status="verified_employer_found",manual_review_required=True,archival_review_priority="medium",next_action=action)],
        research_attempts=[dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text="Frederick G. Kilgour, Frederick Gridley Kilgour; NARA page 249, OCLC career dates, Harvard archival discovery, obituaries and wartime appointment sequence.",
            query_variant_type="civilian_employer_documentary_and_date_review",outcome="source_reviewed",sources_reviewed=5,
            research_notes=note+" "+timing,rejection_reasons="Later Yale and State Department employment are not pre-OSS. The immediate military or government predecessor is not securely isolated.",
            next_action=action,research_agent_version=P+"v1")])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
