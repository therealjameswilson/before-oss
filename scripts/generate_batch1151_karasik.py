"""Monroe Karasik's documented civilian work on printed page 241."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1151-karasik-"
PID = "1e8c5a23-1bf8-578a-97ee-46aa8199228d"
OUT = ROOT / "research/evidence-monroe-karasik_batch-1151_2026-11-30.json"
MATCH = ("The exact distinctive name and nonshared protected field agree in the Box 391 index and the March 24, 1943 Army entry. "
         "Its civilian law grouping corroborates the contemporary department and court records. Dartmouth and the Washington Post separately identify "
         "the same lawyer as a wartime OSS staff member; his later testimony confirms the civilian and Army sequence. The index's note also AS is not expanded.")
ACTION = ("Compare separation papers from Justice and the March 1943 Army and personnel orders in Box 391. "
          "Identify the first Army posting and the exact transfer date. Check Roxy payroll and publication contracts if available.")


def build():
    def src(tag, *args, **extra):
        return dict(source(P+tag,*args), **extra)

    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"].split("#")[0]+"#page=241",
             locator="Printed p. 241, row 9; Monroe Karasik",archival_identifier="RG 226, Entry A1-224, Box 391"),
        dict(army,key=P+"army",locator="March 24, 1943 entry; exact name and nonshared field, identifier omitted"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; entry date, grade and civilian occupation field definitions"),
        dict(codes,key=P+"codes",locator="PDF image 171, civilian group 0-22, lawyers and judges"),
        src("letter","https://archive.dartmouthalumnimagazine.com/article/1940/1/1/1931","1931 class notes: Monroe Karasik's letter",
            "Monroe Karasik, quoted in class notes","Dartmouth Alumni Magazine","1940-01",
            "Paragraph beginning 'From Monroe Karasik'; contemporary role and legal division",C),
        src("judgment","https://www.justice.gov/atr/page/file/1173546/dl?inline=#page=22",
            "United States v. Swiss Bank Corporation, final judgment and counsel list",
            "U.S. District Court for the District of New Jersey","Trade Cases reprint in Justice Department filing",
            "1941-12-17","Appendix A-21 / PDF image 22; counsel for U.S. plaintiff",A,
            archival_identifier="Civil Action 1920; 1940–1943 Trade Cases ¶56,188; exhibit in 1:19-cv-13252"),
        src("testimony","https://www.congress.gov/89/crecb/1965/10/07/GPO-CRECB-1965-pt19-10-2.pdf",
            "Monroe Karasik's testimony, printed in the Congressional Record","Senate Foreign Relations subcommittee; Monroe Karasik",
            "Congressional Record, Congress.gov","1965-10-07",
            "Printed pp. 26352–26353; Hickenlooper questions on early law practice, Justice, the Army and post-Army work",A),
        src("dartmouth","https://archive.dartmouthalumnimagazine.com/article/1993/3/1/deaths","Deaths: Monroe Karasik, Dartmouth class of 1931",
            None,"Dartmouth Alumni Magazine","1993-03",
            "Class of 1931 entry: school, early theatre and writing work, Justice and Army/OSS sequence",C),
        src("post","https://www.washingtonpost.com/archive/local/1992/07/31/monroe-karasik-dies-at-81/67f0e4d4-555a-4ee6-9b0b-b86e0ff29573/",
            "Monroe Karasik dies at 81",None,"The Washington Post","1992-07",
            "Biographical paragraphs: Brooklyn Law, prewar Antitrust Division, then OSS and State",C),
    ]
    orgs = [
        dict(key=P+"justice",organization_id="9e3f0482-04d1-5745-ac04-4ed0d5132090",
             canonical_name="U.S. Department of Justice",historical_name="United States Department of Justice",
             aliases=["Department of Justice"],organization_type="federal executive department",sector="federal_government",
             city="Washington",state_or_region="District of Columbia",country="United States",
             normalization_notes="Existing canonical department reused. Named divisions and titles are preserved in the person-level evidence; a division is not a successor employer."),
        dict(key=P+"roxy",canonical_name="Roxy Theatre",historical_name="Roxy Theatre",organization_type="theatre",
             sector="arts_and_culture",country="United States",normalization_notes="Historical theatre named in the alumni account; no owner or corporate parent is inferred."),
        dict(key=P+"street",canonical_name="Street & Smith",historical_name="Street & Smith",organization_type="publisher",
             sector="journalism_and_media",country="United States",normalization_notes="Documented buyer of stories, not asserted to be a salaried employer."),
        dict(key=P+"brooklyn",canonical_name="Brooklyn Law School",historical_name="Brooklyn Law School",organization_type="law school",
             sector="academia_and_research",city="Brooklyn",state_or_region="New York",country="United States"),
        dict(key=P+"dartmouth",organization_id="876621b2-b018-55a7-800e-242fe98b2deb",canonical_name="Dartmouth College",
             historical_name="Dartmouth College",organization_type="college",sector="academia_and_research",city="Hanover",
             state_or_region="New Hampshire",country="United States",normalization_notes="The published claim is student affiliation, not employment."),
        dict(key=P+"army-org",organization_id="d302194c-74c0-5a52-9835-94c9b414540c",canonical_name="United States Army",
             historical_name="U.S. Army",organization_type="military service",sector="military",country="United States",
             normalization_notes="Existing service branch. No more specific unit is inferred."),
    ]
    aff, claims = [], []
    # These are dates of observation unless the source actually places a start.
    for tag, org, wording, relation, role, start, end, precision, confidence, quality, statement, time, support, is_last in (
        ("justice-career","justice","Anti-Trust Division, Department of Justice","employment","Special Attorney, Antitrust Division",
         None,None,"Documented in January 1940 and December 1941; exact departure date unknown","high",A,
         "Monroe Karasik was a Justice Department antitrust attorney before entering the Army. It is his last identifiable civilian employer before service.",
         "His January 1940 letter identifies his office; the December 1941 counsel list calls him a special assistant to the Attorney General. "
         "His testimony sequences New York practice, Justice, then the Army. No exact hire or separation date, formal promotion, or direct Justice-to-OSS transfer is asserted.",
         ("letter","judgment","testimony","post"),True),
        ("roxy-work","roxy","Roxy Theatre","employment","Stage manager",None,None,
         "While attending law school; exact dates and terms unknown","medium",C,
         "Dartmouth's alumni account reports that Karasik worked as a stage manager at the Roxy Theatre during law school.",
         "One retrospective institutional source gives the venue and role. Neither a contract nor independent dates are available.",("dartmouth",),False),
        ("story-sales","street","Street & Smith","professional_affiliation","Author, sold magazine fiction",None,None,
         "While attending law school; titles and transaction dates unknown","medium",C,
         "Dartmouth's alumni account reports that Karasik sold horror and mystery stories to Street & Smith while in law school.",
         "Sale of stories is not evidence of a staff post or a salary. The account does not identify specific published stories.",("dartmouth",),False),
        ("early-practice",None,None,"unknown","Lawyer in private practice","1936",None,"Year stated in testimony; firm and dates of employment unknown","high",A,
         "Karasik testified that he began practicing law in 1936 and practiced in New York City before joining Justice.",
         "His first-person testimony establishes profession and sequence, not a particular firm or whether he was a sole practitioner.",("testimony","dartmouth"),False),
        ("law-school","brooklyn","Brooklyn Law School","student","Law student",None,None,"Before legal practice in 1936; exact attendance dates unverified","high",A,
         "Karasik attended and graduated from Brooklyn Law School before his civilian law practice.",
         "His congressional testimony names the school and places it before practice in New York. The two retrospectives independently corroborate the school.",("testimony","dartmouth","post"),False),
        ("college","dartmouth","Dartmouth College","student","English student",None,"1931","Undergraduate class year","high",C,
         "Karasik attended Dartmouth College, majoring in English, in the class of 1931.",
         "The institutional memorial identifies the class and major. This was education, not a college job.",("dartmouth","post"),False),
        ("army-entry","army-org","Army","military_assignment","Army entrant; later reported service as an officer",
         "1943-03-24",None,"Exact Army-entry observation; first OSS duty date unknown","medium",A,
         "An Army entry matches Karasik on March 24, 1943; he later testified that he served as an Army officer.",
         "The Army entry says Private. His testimony describes a later status without a commission date, and Dartmouth places OSS at the end of his wartime Army service. No intervening Army unit or exact transfer date is established.",
         ("army","testimony","dartmouth"),False),
    ):
        key = P+tag
        vis = "published" if confidence=="high" else "publish_qualified"
        aff.append(dict(key=key,person_id=PID,organization_key=P+org if org else None,
                        organization_name_as_found=wording,relationship_type=relation,role_title=role,
                        employer_name_status="named" if relation=="employment" else None,
                        start_date=start,end_date=end,date_precision=precision,last_civilian_pre_service=is_last,
                        pre_oss_temporal_basis="temporal_relation_uncertain" if tag=="army-entry" else "documented_prewar",
                        identity_confidence="high_confidence",claim_confidence=confidence,source_quality=quality,
                        publication_status=vis,research_notes=time))
        claim_type = "last_civilian_pre_service" if is_last else "occupation" if tag=="early-practice" else "other_pre_oss_affiliation"
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,claim_type=claim_type,
                           claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH,match_notes=MATCH,
                           temporal_assessment=time,claim_confidence=confidence,source_quality=quality,publication_status=vis,
                           sources=[dict(source_key=P+s) for s in support]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS archival reviewer",sources=[dict(s,access_date=DATE) for s in docs],
                organizations=orgs,affiliations=aff,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,manual_review_required=True,
                                     research_status="verified_employer_found",archival_review_priority="medium",next_action=ACTION)],
                research_attempts=[dict(key=P+"review",person_id=PID,source_adapter="manual_primary_source_review",attempt_number=2,
                                        started_at=DATE+"T10:50:00-05:00",completed_at=DATE+"T10:54:00-05:00",
                                        query_text="Printed p. 241/9, Box 391: Monroe Karasik; dated antitrust litigation, Dartmouth accounts, Brooklyn Law and Army/OSS chronology.",
                                        query_variant_type="primary_court_and_first_person_chronology",outcome="source_reviewed",sources_reviewed=len(docs),
                                        research_notes=MATCH,rejection_reasons="Later State Department and law-firm positions are out of scope. Magazine sales are not staff employment.",
                                        next_action=ACTION,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
