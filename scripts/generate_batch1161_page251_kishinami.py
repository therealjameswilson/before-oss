"""Record the Camp Shelby assignment and a qualified 1937 founder affiliation."""
import argparse
from contextlib import closing
import csv
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import zipfile

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization

P = "b1161-p251-kishinami-"
ID = "7859af8e-1ca7-5e18-934c-641d71e85a8f"
REGIMENT = "1807a46f-a3a3-56fc-bfac-cbcefafd3a32"
OUT = ROOT / "research/evidence-page251-kishinami_batch-1161_2026-11-30.json"
NCUA_SHA = "9b67a6cf2ccc550a99db007fab157c23df4a66896c19c8cb71d15d9609d04cc3"
NCUA = "https://ncua.gov/files/publications/analysis/call-report-data-2026-06.zip"
UCLA = "https://www.aasc.ucla.edu/da/kochiyama/nps1/locker/aasc-yk-0381_B.pdf#page=2"
JAVA = "https://javadc.org/media/document/java-advocate/JAVA-Advocate-Winter-2015.pdf#page=5"
VETS = "https://442sd.org/learn/soldier/wilbert-hiroshi-kishinami/"
ADVERTISER = "https://the.honoluluadvertiser.com/article/2004/Jun/11/ln/ln50aobituaries.html"
BULLETIN = "https://archives.starbulletin.com/2004/06/11/news/obits.html"
FFIEC = "https://www.ffiec.gov/npw/Institution/Profile/164171"
CENSUS = "https://ldsgenealogy.com/HI/1940-Census-Waialua-HI.htm"


def checked_charter(path):
    with path.open("rb") as fp:
        if hashlib.file_digest(fp, "sha256").hexdigest() != NCUA_SHA:
            raise ValueError("Use the reviewed NCUA June 2026 archive.")
    with zipfile.ZipFile(path) as archive, io.TextIOWrapper(archive.open("FOICU.txt"), encoding="utf-8-sig") as table:
        row, = (record for record in csv.DictReader(table) if record["CU_NUMBER"] == "2049")
    if (row["CU_NAME"], row["YEAR_OPENED"], row["CITY"], row["STATE"]) != ("WAIALUA", "1937", "Waialua", "HI"):
        raise ValueError("Check the credit-union identity and opening year.")
    return row["YEAR_OPENED"]


def build(db, year, started, completed):
    row, = db.execute("""
        SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,r.box_number
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=251 AND r.source_row_number=40
    """).fetchall()
    if row != (ID,"Wilbert H Kishinami","in_progress",1,408) or year != "1937":
        raise ValueError("Recheck the filing, prior research and official opening year.")
    index, *_ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=251",
             archival_identifier="RG 226, Entry A1-224, Box 408",locator="Printed p. 251, row 40, protected field withheld"),
        source(P+"memo",UCLA,"Holding of American-born Japanese troops now at Camp Shelby, Miss. pending further investigation",
               "E. P. Connelly, OSS Personnel Procurement Branch","UCLA Asian American Studies Center, Kochiyama Digital Archive",
               "1943-11-11","Attachment image 2, Kishinami as private in Medical Detachment; cover p. 1 explains transfer not yet ordered",A),
        source(P+"java",JAVA,"OSS Detachment 101, China, Burma, India Theater","Ralph Yempuku",
               "Japanese American Veterans Association, JAVA Advocate","2015","Winter issue p. 5, recollection of Camp Shelby recruitment and Kishinami in the later training cohort",C),
        source(P+"vets",VETS,"Wilbert Hiroshi Kishinami",None,"Sons and Daughters of the 442nd",None,
               "Individual roster entry for 442nd Regimental Combat Team and Military Intelligence Service",B),
        source(P+"advertiser",ADVERTISER,"June 11 obituaries: Wilbert Hiroshi Kishinami",None,
               "Honolulu Advertiser","2004-06-11","Kishinami entry: wartime OSS membership and credit-union founder",C),
        source(P+"bulletin",BULLETIN,"Obituaries: Wilbert Hiroshi Kishinami",None,
               "Honolulu Star-Bulletin","2004-06-11","Kishinami entry: Army service and founding role",C),
        source(P+"ncua",NCUA,"Call Report Quarterly Data, June 2026: FOICU","National Credit Union Administration",
               "National Credit Union Administration","2026-06-30","FOICU.txt; charter 2049, CU_NAME WAIALUA, YEAR_OPENED 1937",A),
        source(P+"nic",FFIEC,"National Information Center institution profile: Waialua Federal Credit Union",
               "Federal Financial Institutions Examination Council","National Information Center",None,
               "RSSD 164171; legal name and federal credit-union classification",A),
        source(P+"census-lead",CENSUS,"1940 U.S. Federal Census index of Waialua, Honolulu, Hawaii",
               "RootsPoint index, republished by LDS Genealogy","LDS Genealogy",None,
               "Wilbert H. indexed by name and approximate age; no occupation or employer used","E_discovery_only"),
    ]
    orgs = [
        dict(supplied_organization(db,"regiment",REGIMENT,"442nd Regimental Combat Team"),key=P+"regiment"),
        dict(key=P+"credit-union",canonical_name="Waialua Federal Credit Union",historical_name="Waialua Federal Credit Union",
             organization_type="federal credit union",sector="finance_and_banking",city="Waialua",
             state_or_region="Hawaii",country="United States",active_dates="1937–",
             normalization_notes="Name as printed in both death notices and the FFIEC profile. NCUA charter 2049 records the opening year. Founding participation is not staff employment."),
    ]
    identity = ("The OSS recruitment memorandum and printed index give the same Wilbert H. Kishinami and "
                "matching protected identifier. The veterans association and Honolulu obituaries expand H. "
                "to Hiroshi and corroborate wartime Army and OSS service. The identifier is not reproduced.")
    army_timing = ("On 11 November 1943 he was a private in the Medical Detachment at Camp Shelby. "
                  "The memo says interviewed candidates were still to be held pending review; it is not "
                  "a transfer order. Yempuku places him in the subsequent OSS-selected training cohort. "
                  "The initial formal transfer date and final intervening assignment remain unverified.")
    credit_timing = ("Two Honolulu death notices describe a founder role without a date. The official NCUA "
                     "record dates the same credit union's opening to 1937; a prewar founding role is an inference "
                     "from these sources. No original charter signatory list, paid staff role or duration is verified.")
    next_action = ("Compare Box 408 with the Camp Shelby recruitment and transfer files for the first OSS appointment. "
                   "Find the original Waialua charter signatories and a 1940 census image or signed pre-Army work history.")
    affiliations, claims = [], []

    def add(key, org, name, role, relation, timing, statement, grade, quality, citations, **dates):
        publish = "publish_qualified" if grade=="medium" else "published"
        affiliations.append(dict(key=P+key,person_id=ID,organization_key=P+org,organization_name_as_found=name,
             role_title=role,relationship_type=relation,pre_oss_temporal_basis="documented_prewar" if grade=="confirmed" else "temporal_relation_uncertain",
             immediate_pre_oss=False,last_civilian_pre_service=False,identity_confidence="confirmed",claim_confidence=grade,
             source_quality=quality,publication_status=publish,research_notes=timing,**dates))
        claims.append(dict(key=P+key+"-claim",person_id=ID,affiliation_key=P+key,claim_type="other_pre_oss_affiliation",
             claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=identity,temporal_assessment=timing,
             source_quality=quality,claim_confidence=grade,publication_status=publish,match_notes=identity,
             sources=[dict(source_key=P+k,support_type="context_only" if k in ("index","nic") else "supports") for k in citations]))

    add("army","regiment","442nd Regimental Combat Team","Private, Medical Detachment at Camp Shelby",
        "military_assignment",army_timing,
        "The 11 November 1943 OSS recruitment memorandum lists Kishinami as a private in the Camp Shelby Medical Detachment before transfer.",
        "confirmed",A,("index","memo","vets","java","advertiser"),
        date_precision="Documented 11 November 1943; tenure unknown",city="Camp Shelby",state_or_region="Mississippi",country="United States")
    add("founder","credit-union","Waialua Federal Credit Union","Reported founder",
        "professional_affiliation",credit_timing,
        "Two Honolulu notices identify Kishinami as a founder of the Waialua credit union, which federal data dates to 1937.",
        "medium",C,("index","advertiser","bulletin","ncua","nic"),
        date_precision="Institution opened 1937; his individual founding activity is not independently dated",
        city="Waialua",state_or_region="Hawaii",country="United States")
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: Kishinami military chronology",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,affiliations=affiliations,claims=claims,
        person_updates=[dict(person_id=ID,identity_status="confirmed",identity_evidence=identity,
            name_variants=["Wilbert Hiroshi Kishinami"],personnel_category="enlisted_army_personnel",commissioned_officer=False,
            research_status="requires_archival_review",manual_review_required=True,archival_review_priority="medium",
            next_action=next_action)],
        research_attempts=[dict(key=P+"attempt",person_id=ID,source_adapter="manual_primary_source_review",attempt_number=2,
            started_at=started,completed_at=completed,query_text="Wilbert H. and Wilbert Hiroshi Kishinami; printed p. 251 row 40; Camp Shelby, Army and OSS; Waialua credit union and 1940 census discovery.",
            query_variant_type="primary_recruitment_memo_and_civilian_institution_review",outcome="source_reviewed",sources_reviewed=len(docs),
            research_notes=army_timing+" "+credit_timing,rejection_reasons="Census index has no confirmed occupation. Founding is not presumed paid. Neither the pending review memorandum nor subsequent training proves a dated transfer.",
            next_action=next_action,research_agent_version=P+"v1")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--ncua-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,checked_charter(args.ncua_archive),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
