"""The civilian and military recruitment pathway for the printed Thoams H. row."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1151-karamessines-"
PID = "9115e792-ec6f-5b0e-b3a6-9f8102e97b2b"
OUT = ROOT / "research/evidence-thomas-karamessines_batch-1151_2026-11-30.json"
MATCH = ("The index prints Captain Thoams H. Karamessines. The contemporary Field Artillery Journal names Captain Thomas H. Karamessines, "
         "corroborating the distinctive surname, middle initial and grade. An original OSS Cairo report documents Karamessines in a matching wartime assignment; "
         "the Washington Post obituary supplies the Army-to-OSS route and civilian chronology. Thoams remains the printed spelling.")
NEXT = ("Confirm the dates of Army entry, commission, OSS selection and prior county departure from Box 391 and the district attorney's employment records. "
        "No exact unit, appointment date, or expansion of H. is inferred.")


def build():
    def src(tag, *args, **extra):
        return dict(source(P+tag,*args), **extra)

    sources = [
        dict(official()[0],key=P+"index",stable_url=official()[0]["stable_url"].split("#")[0]+"#page=241",
             archival_identifier="RG 226, Entry A1-224, Box 391",locator="Printed p. 241/6, Thoams H. Karamessines"),
        src("obit","https://archive.org/download/nsia-KaramessinesThomasHCIA/nsia-KaramessinesThomasHCIA/Karamessines%20Thomas%20H%2002.pdf",
            "T. H. Karamessines, Ex-Chief of CIA Covert Work, Dies","Jean R. Hailey","The Washington Post; Internet Archive scan",
            "1978-09-08","Printed p. B4; early education and the sequence from county office to Army commission and OSS selection",C,
            archival_identifier="nsia-KaramessinesThomasHCIA, scan 02"),
        src("artillery","https://tradocfcoeccafcoepfwprod.blob.core.usgovcloudapi.net/fires-bulletin-archive/1946/SEP_1946/SEP_1946_FULL_EDITION.pdf",
            "For Heroism and Service: Captain Thomas H. Karamessines",None,"The Field Artillery Journal; U.S. Army Fires Bulletin archive",
            "1946-09","Awards list; identity corroboration (name and grade), not a dated commission",C),
        src("cairo","https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-144%20Date%20Estimated%2C%20OSS%20Base%2C%20Cairo%2C%20Seeley%2C%20%5B14%20pgs%5D%20226-210-WN2336%20%28Admin%29.pdf",
            "OSS Middle East report: Cairo X-2 section","Office of Strategic Services","NARA RG 226, digitized by ELIA","1944",
            "X-2 section, Karamessines arrival from London; date estimated by catalogue",A,archival_identifier="RG 226, Entry 210, WN 2336"),
    ]
    orgs = [
        dict(key=P+"nyda",canonical_name="New York County District Attorney's Office",historical_name="New York County District Attorney's Office",
             organization_type="county prosecutor's office",sector="state_or_local_government",city="New York",
             state_or_region="New York",country="United States",normalization_notes="The county office, not District Attorney Dewey personally, is the employer."),
        dict(key=P+"army",organization_id="d302194c-74c0-5a52-9835-94c9b414540c",canonical_name="United States Army",
             historical_name="U.S. Army",organization_type="military service",sector="military",country="United States",
             normalization_notes="Existing service branch. No more specific unit is inferred."),
        dict(key=P+"columbia",organization_id="87e3d52a-9ace-512a-9677-e966b7fbd5e5",canonical_name="Columbia University",historical_name="Columbia University",
             organization_type="university",sector="academia_and_research",city="New York",state_or_region="New York",
             country="United States",normalization_notes="Existing historical institution reused."),
        dict(key=P+"law",canonical_name="Columbia Law School",historical_name="Columbia University School of Law",
             aliases=["Columbia University School of Law"],organization_type="law school",sector="academia_and_research",
             city="New York",state_or_region="New York",country="United States"),
    ]
    aff, claims = [], []
    for tag, name, relation, role, start, end, precision, immediate, last, text, temporal in (
        ("nyda","New York County","employment","Deputy assistant district attorney","1941","1942","Year range reported in obituary",
         False,True,"Thomas H. Karamessines served as a deputy assistant district attorney for New York County in 1941–42 before joining the Army.",
         "The obituary explicitly places county service before joining the Army. It does not give exact county employment dates and does not put him directly from the county office into OSS."),
        ("army","Army; Field Artillery Corps","military_assignment","Commissioned officer, Field Artillery Corps",None,None,"Army-to-OSS sequence explicit; exact dates and unit unknown",
         True,False,"Karamessines was commissioned in Army Field Artillery and was then selected for OSS.",
         "The obituary places OSS selection after his Army commission; the artillery journal corroborates the later captain grade, and the Cairo report records wartime OSS attachment. No particular predecessor unit or transfer date is given."),
        ("columbia","Columbia University","student","Undergraduate student",None,"1938","Graduation year in obituary",
         False,False,"The obituary gives Columbia University as his undergraduate institution, with graduation in 1938.",
         "This earlier degree is not employment. Neither dates of attendance nor payroll work are asserted."),
        ("law","Columbia University law school","student","Law student",None,"1940","Graduation year inferred from two years after the recorded 1938 degree",
         False,False,"The obituary reports that Karamessines graduated from Columbia's law school two years after graduating from the university in 1938.",
         "The source places this degree before the county position and does not establish paid work at Columbia."),
    ):
        key = P+tag
        confidence = "medium" if relation=="student" else "high"
        vis = "publish_qualified" if confidence=="medium" else "published"
        aff.append(dict(key=key,person_id=PID,organization_key=key,organization_name_as_found=name,
                        employer_name_status="named" if relation=="employment" else None,
                        role_title=role,relationship_type=relation,start_date=start,end_date=end,date_precision=precision,
                        immediate_pre_oss=immediate,last_civilian_pre_service=last,
                        pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar",
                        identity_confidence="high_confidence",claim_confidence=confidence,source_quality=C,
                        publication_status=vis,research_notes=temporal))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,
                           claim_type=("immediate_pre_oss_affiliation" if immediate else "last_civilian_pre_service" if last else "other_pre_oss_affiliation"),
                           claim_text=text,evidence_paraphrase=text,identity_match_assessment=MATCH,match_notes=MATCH,
                           temporal_assessment=temporal,source_quality=C,claim_confidence=confidence,publication_status=vis,
                           sources=[dict(source_key=P+"obit"),*[dict(source_key=P+t,support_type="context_only")
                                                              for t in ("index","artillery","cairo")]]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS archival reviewer",sources=[dict(s,access_date=DATE) for s in sources],
                organizations=orgs,affiliations=aff,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Thomas H. Karamessines"],manual_review_required=True,
                                     research_status="verified_employer_found",archival_review_priority="medium",next_action=NEXT)],
                research_attempts=[dict(key=P+"review",person_id=PID,source_adapter="manual_primary_source_review",attempt_number=2,
                                        started_at=DATE+"T10:54:00-05:00",completed_at=DATE+"T10:58:00-05:00",
                                        query_text="Printed p. 241/6, Box 391; Thoams/Thomas H. Karamessines; scanned Post obituary, Field Artillery Journal, and original OSS Cairo report.",
                                        query_variant_type="printed_variant_and_predecessor_chronology",outcome="source_reviewed",sources_reviewed=len(sources),
                                        research_notes=MATCH,rejection_reasons="The obituary scan is dated September 8, not the date supplied by a secondary retelling. Neither Columbia affiliation is employment.",
                                        next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
