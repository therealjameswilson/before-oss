"""Replay the documented Houston, Hoskins, and Hottelet careers on page 217."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1127-p217-careers-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 217 career review"
OUTPUT = ROOT / "research/evidence-page217-careers_batch-1127_2026-11-30.json"
HOUSTON = "fad29434-a7b2-59bb-9a49-afa37737e7ed"
HOSKINS = "c6931e39-1928-5aaa-811d-16d01a43c7b0"
HOTTELET = "8154ab50-9bb5-5da5-83de-ce74a80f897c"

MATCH = {
    HOUSTON: ("The index's Lawrence R. Houston and its JAGD notation agree with Lawrence Reid Houston's agency biography "
              "and his firsthand testimony about his Army Judge Advocate General training and assignment to OSS.",
              "Review Box 351 for the original orders and exact date; Houston recalled spring 1944 and a CIA account gives July for commissioning."),
    HOSKINS: ("The distinctive name Harold B. Hoskins links the index to the lieutenant colonel in the State Department's 1942 and 1943 "
              "records. The Foreign Service Journal expands Boies and identifies his later career and Cannon Mills connection. "
              "The declassified operational history identifies the same officer and Near East mission in an OSS context.",
              "Review Box 350 for the Army and OSS appointment dates and verify when Cannon Mills employment ended."),
    HOTTELET: ("The unusually distinctive full indexed form Richard C. Hottelet matches the National Archives account of the wartime OWI "
               "employee. A 1941 diplomatic telegram and a contemporary wire report independently identify his United Press work. "
               "This identity match does not establish an OSS appointment.",
               "Review Box 350 and the cited OWI correspondence to learn why he was indexed and whether he ever had an OSS assignment."),
}


def build():
    index, *_ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 350–351",
                    locator="Printed p. 217/7, /14, /41; protected fields omitted")]
    records = (
        ("houston-bio","https://www.cia.gov/readingroom/docs/CIA-RDP75-00001R000200120043-6.pdf",
         "Lawrence Reid Houston: career summary","Central Intelligence Agency","CIA FOIA Electronic Reading Room",None,
         "p. 1, paragraph on White & Case, Army entry, and OSS assignment",A,"CIA-RDP75-00001R000200120043-6"),
        ("houston-award","https://www.cia.gov/readingroom/docs/CIA-RDP84-00313R000300190009-0.pdf",
         "Nomination statement of Lawrence R. Houston for the Rockefeller Public Service Award","Central Intelligence Agency",
         "CIA FOIA Electronic Reading Room",None,"Nomination statement, opening paragraph; law firm, Judge Advocate General school and OSS placement",A,"CIA-RDP84-00313R000300190009-0"),
        ("houston-senate","https://www.intelligence.senate.gov/wp-content/uploads/2024/08/sites-default-files-hearings-102894.pdf",
         "Review of Intelligence Organization: Lawrence Houston testimony",
         "Lawrence R. Houston","U.S. Senate Select Committee on Intelligence","1991-05-16",
         "Declassified May 16, 1991 hearing, reprinted with the 1992 hearings on S. 2198 and S. 421, printed p. 91; changed orders before graduation",A,None),
        ("school","https://www.jagcnet.army.mil/Home/public/jagcHistory.html",
         "U.S. Army JAG Corps 250th Anniversary: History","United States Army Judge Advocate General's Corps","United States Army",None,
         "World War II section, Judge Advocate General's School and its Officer Candidate School in Ann Arbor",A,None),
        ("hoskins-telegram","https://history.state.gov/historicaldocuments/frus1942v04/d20",
         "The Secretary of State to the Ambassador in the United Kingdom (Winant)","U.S. Department of State","Office of the Historian",
         "1942-08-27","FRUS 1942, vol. IV, doc. 20, para. 10; prior State service and Army grade",A,"740.0011 European War 1939/23914a"),
        ("hoskins-hull","https://history.state.gov/historicaldocuments/frus1943v04/d816",
         "The Secretary of State to President Roosevelt, with summary of Hoskins’ report","Cordell Hull","Office of the Historian",
         "1943-05-07","FRUS 1943, vol. IV, doc. 816, pp. 781–782; exact name, grade and Near East mission",A,None),
        ("hoskins-iscap","https://www.archives.gov/files/declassification/iscap/pdf/2014-090-doc-1-part-8.pdf",
         "ISCAP Appeal 2014-090, document 1, part 8","Interagency Security Classification Appeals Panel (release)",
         "National Archives and Records Administration",None,"Passage on Harold B. Hoskins’ early-1943 Near East mission; OSS and textile industry context",A,"ISCAP 2014-090, document 1, part 8"),
        ("hoskins-fsj","https://afsa.org/sites/default/files/fsj-1955-04-april_0.pdf",
         "FSI Director Named","The Foreign Service Journal","American Foreign Service Association","1955-04",
         "April 1955 issue, section headed FSI Director Named; full name and Cannon Mills tenure",B,None),
        ("hoskins-obit","https://www.washingtonpost.com/archive/local/1977/04/27/hb-hoskins-ex-director-of-institute-for-state-dept/d2ac4715-ea4a-42ee-83bb-4ae852b38526/",
         "H. B. Hoskins, Ex-Director of Institute for State Dept.","The Washington Post","The Washington Post","1977-04-27",
         "Career paragraphs; Cannon Mills among textile firms, then State and Army",C,None),
        ("hot-frus","https://history.state.gov/historicaldocuments/frus1941v02/d545",
         "The Chargé in Germany (Morris) to the Secretary of State, telegram 975","Leland B. Morris","Office of the Historian","1941-03-15",
         "FRUS 1941, vol. II, doc. 545, p. 614; identifies Hottelet’s United Press bureau",A,None),
        ("hot-newspaper","https://dailyiowan.lib.uiowa.edu/DI/1941/di1941-03-16.pdf",
         "Nazis Arrest UP Employe, R. C. Hottelet","Associated Press","The Daily Iowan; University of Iowa Libraries","1941-03-16",
         "Berlin dateline, article naming Richard C. Hottelet and United Press employment",C,None),
        ("hot-owi","https://text-message.blogs.archives.gov/2014/12/23/richard-c-hottelet-government-employee/",
         "Richard C. Hottelet, Government Employee","David Langbart","National Archives and Records Administration","2014-12-23",
         "Posting sequence and cited State central file 103.91616/387 (July 31, 1942 and subsequent)",B,None),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE,document_number=dn)
                   for k,u,t,a,r,d,l,q,dn in records)
    orgs = [
        dict(key=P+"white",canonical_name="White & Case",historical_name="White & Case",aliases=["White and Case"],
             organization_type="law firm",sector="law",city="New York",state_or_region="New York",country="United States"),
        dict(key=P+"jag",organization_id="02ddd919-b51d-50a6-bf3a-9495c48d0f2c",
             canonical_name="The Judge Advocate General’s School",historical_name="The Judge Advocate General’s School",
             aliases=["JAG School"],organization_type="U.S. Army military law school",sector="military",country="United States",
             normalization_notes="The 1944 program identifies Army Service Forces and the Ann Arbor venue. It is not a University of Michigan employment or academic-degree claim."),
        dict(key=P+"cannon",canonical_name="Cannon Mills, Inc.",historical_name="Cannon Mills, Inc.",aliases=["Cannon Mills"],
             organization_type="textile manufacturer",sector="business_and_industry",country="United States",
             normalization_notes="1930s–1940s employer named retrospectively; no successor or specific operating location inferred."),
        dict(key=P+"state",organization_id="4d2fbb5f-218d-5445-b7b3-4c2fd22f0286",canonical_name="United States Department of State",
             historical_name="Department of State",aliases=["U.S. Department of State"],organization_type="federal executive department",
             sector="federal_government",city="Washington",state_or_region="District of Columbia",country="United States",
             normalization_notes="Government assignments remain distinct from private employment."),
        dict(key=P+"up",organization_id="ea6250da-ba89-5ae0-8c8c-d3d2897c6a21",canonical_name="United Press",
             historical_name="United Press",organization_type="news agency",sector="journalism_and_media",city="New York",
             state_or_region="New York",country="United States",active_dates="1907-1958 under this name",
             normalization_notes="The 1942 agency name is preserved and not silently replaced by United Press International."),
        dict(key=P+"owi",organization_id="c48b74b9-1a67-5480-bb47-8dd73d10abf4",canonical_name="Office of War Information",
             historical_name="American Office of War Information",aliases=["OWI"],organization_type="federal agency",
             sector="federal_government",country="United States",active_dates="1942-1945",
             normalization_notes="Existing canonical wartime agency reused; government assignment is not labeled civilian private employment."),
    ]
    affiliations, claims, people, attempts = [], [], [], []

    def add(key,pid,org,found,role,relationship,basis,statement,temporal,quality,confidence,evidence,**extra):
        identity, _ = MATCH[pid]
        published = "publish_qualified" if confidence == "medium" else "published"
        claim_type = ("immediate_pre_oss_affiliation" if extra.get("immediate_pre_oss") else
                      "last_civilian_pre_service" if extra.get("last_civilian_pre_service") else "other_pre_oss_affiliation")
        affiliations.append(dict(key=P+key,person_id=pid,organization_key=P+org,organization_name_as_found=found,
                                 role_title=role,relationship_type=relationship,pre_oss_temporal_basis=basis,
                                 identity_confidence="high_confidence",publication_status=published,claim_confidence=confidence,
                                 source_quality=quality,research_notes=temporal,**extra))
        refs = [dict(source_key=P+k,support_type="supports" if direct else "context_only") for k,direct in evidence]
        refs.append(dict(source_key=P+"index",support_type="context_only"))
        claims.append(dict(key=P+key+"-claim",person_id=pid,affiliation_key=P+key,claim_type=claim_type,
                           claim_text=statement,evidence_paraphrase=temporal,identity_match_assessment=identity,
                           temporal_assessment=temporal,source_quality=quality,claim_confidence=confidence,
                           publication_status=published,match_notes=identity,sources=refs))

    add("houston-law",HOUSTON,"white","White & Case","Private law practice","employment","strongly_date_bounded",
        "Lawrence Reid Houston worked in private law practice at White & Case from September 1939 through February 1943.",
        "The CIA career summary dates the firm's work through February 1943 and Army entry to the following month. The separate nomination corroborates the firm and sequence. This is the last civilian employer, not the direct OSS predecessor.",
        A,"confirmed",(("houston-bio",True),("houston-award",True)),start_date="1939-09",end_date="1943-02",
        date_precision="Start and end months stated",city="New York",state_or_region="New York",country="United States",
        employer_name_status="named",last_civilian_pre_service=True)
    add("houston-school",HOUSTON,"jag","Judge Advocate General’s Officer Candidate School","Army officer candidate","military_assignment","explicit_immediate",
        "Houston went to OSS after the Army Judge Advocate General’s Officer Candidate School, where he received changed orders just before graduation.",
        "His Senate testimony establishes the transfer sequence directly. He recalled graduating in spring 1944; the CIA nomination places commissioning in July. The sources do not establish the exact graduation or OSS reporting day. The military school was located at the University of Michigan, not an employer or proof of university enrollment.",
        A,"confirmed",(("houston-senate",True),("houston-award",True),("school",False),("houston-bio",False)),
        date_precision="Transfer sequence and year confirmed; exact dates not assigned",end_date="1944",
        city="Ann Arbor",state_or_region="Michigan",country="United States",immediate_pre_oss=True)
    add("hoskins-textile",HOSKINS,"cannon","Cannon Mills, Inc.","Textile industry work","employment","documented_prewar",
        "Cannon Mills was one of Harold B. Hoskins’ earlier textile employers.",
        "The Foreign Service Journal describes long service at Cannon Mills; an obituary places the named firm among his interwar textile employers before the 1941 State Department role. Exact dates, title and the last civilian employer are not known.",
        B,"high",(("hoskins-fsj",True),("hoskins-obit",True),("hoskins-hull",False)),
        date_precision="Interwar employment, no verified appointment or departure date",country="United States",employer_name_status="named")
    add("hoskins-state",HOSKINS,"state","State Department","State Department official","government_assignment","documented_prewar",
        "Hoskins worked at the State Department before the wartime Army mission documented in 1942–43.",
        "The August 1942 telegram records about a year and a half in the State Department and that he was then on indefinite leave. The May 1943 correspondence confirms the mission. Neither specifies an OSS transfer or effective end of State employment.",
        A,"high",(("hoskins-telegram",True),("hoskins-hull",False),("hoskins-iscap",False)),
        date_precision="Approximate duration documented in August 1942; effective dates not assigned",country="United States")
    add("hot-united-press",HOTTELET,"up","United Press","Foreign correspondent","employment","documented_prewar",
        "Richard C. Hottelet worked for United Press at its Berlin bureau in March 1941.",
        "A dated diplomatic telegram and a contemporary news dispatch establish the Berlin newsroom role before OSS existed. Separate NARA records document later Office of War Information work. The OSS index is not itself proof of a transfer or assignment.",
        A,"confirmed",(("hot-frus",True),("hot-newspaper",True),("hot-owi",False)),start_date="1941-03-15",end_date="1941-03-15",
        date_precision="Dated observation only; does not give tenure dates",city="Berlin",country="Germany",employer_name_status="named")
    add("hot-war-info",HOTTELET,"owi","Office of War Information","Assistant representative, Overseas Operations Branch (London)",
        "government_assignment","temporal_relation_uncertain","Hottelet worked in the Office of War Information, later at its London office.",
        "A NARA archivist cites 1942 and subsequent State Department correspondence for OWI work between his newspaper and CBS stints. This is not evidence that OWI transferred him to OSS or that he was employed by OSS.",
        B,"medium",(("hot-owi",True),("hot-frus",False)),country="United Kingdom",
        date_precision="Separate 1942-era wartime assignment; relationship to index filing unknown")

    for row,pid,status,priority,query,checked in (
        (7,HOSKINS,"documented_prewar_employer_found","medium","Harold B. and Harold Boies Hoskins; Cannon Mills; State Department; Near East and OSS reports",6),
        (14,HOTTELET,"documented_prewar_employer_found","high","Richard C. Hottelet; OSS, United Press Berlin, CBS entrance date and OWI personnel correspondence",4),
        (41,HOUSTON,"verified_employer_found","low","Lawrence R. and Lawrence Reid Houston; OSS and JAG; White & Case; CIA biographies and Senate testimony",5),
    ):
        identity, action = MATCH[pid]
        flags = dict(personnel_category="commissioned_army_officer",commissioned_officer=True) if pid != HOTTELET else {}
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=identity,research_status=status,
                           manual_review_required=pid!=HOUSTON,next_action=action,archival_review_priority=priority,**flags))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 217/{row}: {query}.",query_variant_type="page217_named_employer_and_agency_records",
                             attempt_number=1,started_at=DATE+"T01:40:00-05:00",completed_at=DATE+"T01:44:00-05:00",
                             outcome="source_reviewed",sources_reviewed=checked,research_notes=identity,
                             next_action=action,research_agent_version=VERSION))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,organizations=orgs,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
