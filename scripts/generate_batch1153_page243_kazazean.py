"""Direct May 1944 OSS interview and corroborating Army entry for Kazazean."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1153-p243-kazazean-"
OUT = ROOT / "research/evidence-page243-kazazean_batch-1153_2026-11-30.json"
PERSON = "fc415e67-3235-537b-9bdf-8a81fb7a1b27"
RECORD = "9779af7e-a43a-5a7d-bf32-5fbecc869ac7"
MATCH = ("The contemporary OSS board interview names Arthur Kazazean exactly and reports Army entry in June 1942. "
         "The official Army enlistment data has one entry under this exact given name and surname, dated June 24, 1942; "
         "the Army record and board interview agree on their protected field. The shorter field printed in the OSS index "
         "does not match and is not corrected. The distinctive exact name, direct OSS interview and independent Army corroboration "
         "support a high-confidence, not confirmed, index link.")
ACTION = ("Compare the original Box 394 file against the board interview and June 1942 enlistment before making any field correction. "
          "Seek the civilian appointment documents and Army reporting orders to identify the exact War Department office and prior Army unit.")


def validate_scope(db):
    record = db.execute("""
        SELECT r.source_record_id,r.source_row_number,r.box_number,p.display_name,p.research_status
        FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE r.source_page=243 AND p.person_id=?
    """,(PERSON,)).fetchall()
    if record != [(RECORD,23,394,"Arthur Kazazean","not_started")]:
        raise ValueError("Recheck the Box 394 index row and its current research status.")


def build():
    idx, army, _, _ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=243",archival_identifier="RG 226, Entry A1-224, Box 394",
             locator="Printed p. 243, row 23; index field preserved separately"),
        dict(army,key=P+"army",locator="Army entry dated June 24, 1942; matched privately to the OSS interview, not the shortened index field"),
        dict(source(P+"board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=58",
            "OSS personnel examination board minutes, Allied Armies in Italy","Office of Strategic Services",
            "Hoover Institution Library & Archives, Millard Preston Goodfellow papers","1944-05",
            "PDF image 58, paragraph LXIX; only Arthur Kazazean’s service and civilian chronology",A),
            archival_identifier="HIA-GOODFELLOW-4-A-9-9-9",
            rights_notes="Short project paraphrase only; protected field and unrelated information omitted."),
    ]
    organizations = [
        dict(key=P+"war",organization_id="68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961",canonical_name="United States War Department",
             historical_name="War Department",aliases=["U.S. War Department"],organization_type="federal executive department",
             sector="federal_government",city="Washington",state_or_region="District of Columbia",country="United States",
             active_dates="1789-1947",normalization_notes="The wartime department is retained separately from its later successor institutions. Military Intelligence Service wording remains visible in the affiliation."),
        dict(key=P+"army-org",organization_id="d302194c-74c0-5a52-9835-94c9b414540c",canonical_name="United States Army",
             historical_name="U.S. Army",organization_type="military service",sector="military",country="United States",
             normalization_notes="Existing service branch. No more specific unit is inferred."),
    ]
    items = [
        ("war","War Department","employment","Civilian staff member preparing an Arabic booklet",None,True,
         "The OSS board interview records that Kazazean worked as a civilian for the War Department preparing an Arabic booklet before Army entry.",
         "This is his last documented civilian employer before the June 1942 Army entry. The report gives no exact end date, office or pay terms. Military service intervened before OSS.",
         "documented_prewar","last_civilian_pre_service","Before June 1942 Army entry; exact employment dates unknown"),
        ("army-org","Army","military_assignment","Army news bulletin writer","Italy",False,
         "The OSS board interview describes Army news-bulletin work in Bari before Kazazean's recruitment there for OSS.",
         "The interview reports entry into the Army in June 1942, Army work in Bari, and assignment to OSS in December 1943. It does not give exact individual orders, the last day of the previous work, or his Army unit.",
         "probable_immediate","other_pre_oss_affiliation","Army work in Bari before OSS assignment in December 1943"),
    ]
    affiliations, claims = [], []
    for org, name, relation, role, country, last, statement, timing, basis, kind, precision in items:
        key = P+org+"-role"
        affiliations.append(dict(key=key,person_id=PERSON,organization_key=P+org,organization_name_as_found=name,
            relationship_type=relation,role_title=role,occupation=role,employer_name_status="named" if last else None,
            city="Bari" if country else None,country=country,date_precision=precision,last_civilian_pre_service=last,
            immediate_pre_oss=False,pre_oss_temporal_basis=basis,identity_confidence="high_confidence",
            claim_confidence="high",source_quality=A,publication_status="published",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PERSON,affiliation_key=key,claim_type=kind,
            claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH,match_notes=MATCH,
            temporal_assessment=timing,claim_confidence="high",source_quality=A,publication_status="published",
            sources=[dict(source_key=P+"board"),dict(source_key=P+"army",support_type="context_only"),
                     dict(source_key=P+"index",support_type="context_only")]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: May 1944 OSS board interview",
        sources=[dict(s,access_date=DATE) for s in docs],organizations=organizations,affiliations=affiliations,claims=claims,
        person_updates=[dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=MATCH,manual_review_required=True,
            research_status="verified_employer_found",archival_review_priority="high",next_action=ACTION)],
        research_attempts=[dict(key=P+"review",person_id=PERSON,source_adapter="manual_primary_source_review",attempt_number=1,
            query_text="Arthur Kazazean and Kazazian; pre-Army civilian work, OSS founding records and Hoover Archives May 1944 board minutes; separate pinned Army name and field confirmation.",
            query_variant_type="exact_name_and_contemporary_personnel_interview",outcome="source_reviewed",sources_reviewed=3,
            started_at=DATE+"T12:40:30-05:00",completed_at=DATE+"T12:43:45-05:00",research_notes=MATCH,
            rejection_reasons="The index field does not corroborate an exact match and was not repaired. Variant-spelled people and the 1956 voyage listing do not establish a pre-OSS job.",
            next_action=ACTION,research_agent_version=P+"v1")])


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        validate_scope(db)
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
