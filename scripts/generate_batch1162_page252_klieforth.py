"""Review Alexander A. Klieforth's own chronology and his matching Army card."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization

P = "b1162-p252-klieforth-"
OUT = ROOT / "research/evidence-page252-klieforth_batch-1162_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1162_page252_klieforth.csv"
ID = "138645a8-24d2-5aef-870a-2166bb437015"
STATE = "4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"
FLETCHER = "9e530bde-2638-5755-affc-91b5349ed405"
REVIEWER = "Before OSS evidence review: Klieforth’s civilian and military chronology"
ORAL = "https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004kli01/2004kli01.pdf#page=1"
ADST = "https://adst.org/Readers/Indonesia.pdf#page=338"
SNC = "https://internal.snc.edu/alumni/awards/recipientsalphaorder.html"
MEMOIR = "https://www.electricscotland.com/familytree/newsletters/leslie/GFDUJanFebMar2013.pdf#page=2"
FATHER = "https://history.state.gov/departmenthistory/people/by-name/k"


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review dates are not ordered.")
    pinned=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pinned,252):
        raise ValueError("Use the pinned page 252 evidence.")
    row,=db.execute("""
        SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,r.box_number,r.source_record_id
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=252 AND r.source_row_number=38
    """).fetchall()
    item,=(r for r in comparison["rows"] if r["page"]==252 and r["row"]==38)
    hit,=item["matches"]
    if row[:5]!=(ID,"Alexander A Klieforth","not_started",0,410) or (
        item["person_id"],item["source_record_id"],item["comparison_basis"],item["shared_identifier"],
        hit["name_alignment"],hit["army_entry_date_code"],hit["civilian_occupation_code"],hit["private_card_context"]["layout"],
        hit["private_card_context"]["birth_year_code"],census["counts_by_printed_row"]["38"]
    ) != (ID,row[5],"exact_eight_digit",False,"name_agrees","290244","105","enlistment","18",{"middle_agrees":1}):
        raise ValueError("Do not attach the older diplomat’s chronology to this filing.")
    candidate,=db.execute("""
        SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
        AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
    """,(ID,row[5],hit["record_ordinal"])).fetchone()
    index,army,tech,codes=official()
    sources=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=252",
             archival_identifier="RG 226, Entry A1-224, Box 410",locator="Printed p. 252, row 38; protected field withheld"),
        dict(army,key=P+"army",locator="29 February 1944, exact nonshared field and 1918 birth-year agreement"),
        dict(tech,key=P+"tech",locator="PDF image 45, ordinary enlistment fields"),
        dict(codes,key=P+"codes",locator="PDF image 171, category 1-05, general office clerks"),
        source(P+"oral",ORAL,"Interview with Alexander A. L. Klieforth","Alexander A. L. Klieforth, interviewed by Cliff Groce",
               "Association for Diplomatic Studies and Training / Library of Congress","1988-08-15",
               "PDF images 1–2 on Cali assignment; images 17 and 19 on OSS service and the older diplomat",B),
        source(P+"adst",ADST,"Indonesia: Foreign Affairs Oral History Reader","Association for Diplomatic Studies and Training",
               "Association for Diplomatic Studies and Training","2011",
               "PDF image 338, introductory chronology under Alexander A. L. Klieforth; birth year, diplomas and Foreign Service entry",B),
        source(P+"snc",SNC,"Alumni Award Recipients by Alphabetical Order",None,"St. Norbert College",None,
               "Alexander A. Klieforth, class of 1940, social sciences",B),
        source(P+"memorial",MEMOIR,"Alexander Leslie Klieforth memorial notice","Barrie Leslie",
               "Down Under, Clan Leslie Society newsletter","2013",
               "PDF image 2; 1918 birth, first Colombian posting and reported special leave application to join Army/OSS in 1944",C),
        source(P+"father",FATHER,"Principals and Chiefs Alphabetical Listing: K","Office of the Historian",
               "U.S. Department of State",None,"Alfred Will Klieforth, born 1889: a different diplomat",A),
    ]
    orgs=[
        dict(supplied_organization(db,"state",STATE,"United States Department of State"),key=P+"state"),
        dict(supplied_organization(db,"fletcher",FLETCHER,"Fletcher School of Law and Diplomacy"),key=P+"fletcher"),
        dict(key=P+"snc",canonical_name="St. Norbert College",historical_name="St. Norbert College",
             organization_type="college",sector="academia_and_research",city="De Pere",state_or_region="Wisconsin",
             country="United States",normalization_notes="Alumni list gives 1940 social sciences class; student role only."),
    ]
    identity=("The exact name/field comparison and Army card's 1918 birth year agree with Alexander A. L. Klieforth's "
              "ADST biography. His first-person oral history directly identifies wartime OSS service. The separate State "
              "Department entry for Alfred Will Klieforth (born 1889) is not used as the son’s career.")
    action=("Check Box 410 appointment and transfer orders, then the 1941–44 Foreign Service Lists for Bogotá and Cali. "
            "Confirm the formal OSS effective date and do not assume the Army entry is itself an OSS posting.")
    roles=[
        ("cali","state","U.S. Foreign Service","Vice consul","government_assignment","high",B,"1942","1943",
         "1942–1943 as recalled; exact transfer dates unknown","Cali","Colombia",
         "Klieforth recalled serving as vice consul in Cali, Colombia, in 1942–1943.",
         "The interviewer’s biography dates entry to 1941. The memorial reports leave was sought in 1944 to enter Army/OSS "
         "and the Army card dates to February 1944. January–February orders are missing, so this is an earlier documented civilian posting, not a proven immediate transfer.",
         ("oral","adst","memorial","army"),"probable_immediate"),
        ("bogota","state","U.S. Foreign Service","Earlier Foreign Service posting","government_assignment","medium",C,None,None,
         "Reported first posting after 1941 entry; exact dates and title unknown","Bogotá","Colombia",
         "A memorial identifies Bogotá as Klieforth’s first Foreign Service posting; his own account identifies Cali as the second.",
         "ADST dates entry to 1941, but the city and exact first assignment depend on the memorial. No title is supplied for this post.",
         ("memorial","oral","adst"),"documented_prewar"),
        ("snc","snc","St. Norbert College","Social sciences student","student","high",B,None,"1940",
         "Class of 1940","De Pere","United States",
         "St. Norbert College records Klieforth in its 1940 social sciences class.",
         "The official alumni table and ADST reader agree; this is education rather than employment.",
         ("snc","adst","army"),"documented_prewar"),
        ("fletcher","fletcher","Fletcher School of Law and Diplomacy","Graduate student","student","high",B,None,"1941",
         "Degree reported 1941",None,"United States",
         "ADST’s chronology records a 1941 master’s degree from the Fletcher School of Law and Diplomacy.",
         "The degree is dated before later Colombian and Army service. No employment at Fletcher is asserted.",
         ("adst","oral","army"),"documented_prewar"),
        ("clerk",None,None,"General office clerk","unknown","medium",A,None,None,
         "Recorded 29 February 1944; duration unknown",None,None,
         "The 29 February 1944 Army card records the civilian category of general office clerk.",
         "The coded category is not a job history, employer, or contradiction of the earlier named diplomatic posting. "
         "It is contemporaneous with Army entry; the exact OSS start remains unverified.",
         ("army","tech","codes"),"temporal_relation_uncertain"),
    ]
    affs,claims=[],[]
    for key,org,as_found,role,relationship,confidence,quality,start,end,precision,city,country,statement,timing,refs,temporal in roles:
        publication="published" if confidence=="high" else "publish_qualified"
        affs.append(dict(key=P+key,person_id=ID,organization_key=P+org if org else None,organization_name_as_found=as_found,
            role_title=role,relationship_type=relationship,start_date=start,end_date=end,date_precision=precision,city=city,country=country,
            pre_oss_temporal_basis=temporal,immediate_pre_oss=False,last_civilian_pre_service=False,identity_confidence="high_confidence",
            claim_confidence=confidence,source_quality=quality,publication_status=publication,research_notes=timing))
        claims.append(dict(key=P+key+"-claim",person_id=ID,affiliation_key=P+key,claim_confidence=confidence,source_quality=quality,
            publication_status=publication,claim_type="occupation" if key=="clerk" else "other_pre_oss_affiliation",
            claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,
            temporal_assessment=timing,sources=[dict(source_key=P+"index",support_type="context_only"),
                *[dict(source_key=P+ref,support_type="context_only" if ref in ("army","tech") and key!="clerk" else "supports") for ref in refs]]))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in sources],
        organizations=orgs,affiliations=affs,claims=claims,
        person_updates=[dict(person_id=ID,identity_status="high_confidence",identity_evidence=identity,
            name_variants=["Alexander A. L. Klieforth","Alexander Leslie Klieforth"],
            research_status="requires_archival_review",manual_review_required=True,archival_review_priority="medium",next_action=action)],
        research_attempts=[dict(key=P+"attempt",person_id=ID,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text="Alexander A. Klieforth, Alexander A. L. Klieforth, Alexander Leslie Klieforth; page 252 index, matching Army card, ADST oral history, early U.S. Foreign Service and education.",
            query_variant_type="diplomatic_and_earlier_career_review",outcome="source_reviewed",sources_reviewed=len(sources),
            research_notes=identity,rejection_reasons="The older Alfred Will Klieforth is distinct. A driver's licence reference does not establish paid work. No direct OSS transfer order reviewed.",
            next_action=action,research_agent_version=P+"v1")]),candidate,identity


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,cid,note=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                              args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",cid,"accepted",note,REVIEWER,bundle["bundle_version"]))
