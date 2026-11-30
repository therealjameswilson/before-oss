"""Replay two reviewed careers on printed page 221 without inferring adjacency."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source

DATE = "2026-11-30"
P = "b1131-p221-opening-"
HUNT = "0d2d73be-e7ba-5b98-8494-0e9b9adaa189"
HUNTINGTON = "fd424972-77f8-5b32-8571-d4fd01bc2eff"
OUTPUT = ROOT / "research/evidence-page221-opening_batch-1131_2026-11-30.json"
IDENTITIES = {
    HUNT: "The indexed distinctive name, middle initial and suffix agree with the FBI career report. The CIA profile supplies the same press assignment and the wartime OSS connection, and Brown's institutional record corroborates the educational and military pathway.",
    HUNTINGTON: "The printed Ellery C. Huntington, Colonel, matches the distinctive name and identical grade in the OSS finding aid. Colgate lists Ellery C. Huntington Jr. separately from his father, its athletic director, and dates the junior man's coaching tenure.",
}


def build():
    index = dict(official()[0],key=P+"index",access_date=DATE,
                 archival_identifier="RG 226, Entry A1-224, Boxes 357 and 358",
                 locator="Printed p. 221, rows 11 and 43")
    materials = (
        ("bio","https://www.archives.gov/files/research/jfk/releases/2018/104-10120-10356.pdf",
         "Biographic profile (Part I): E. Howard Hunt","Central Intelligence Agency",
         "National Archives, JFK Assassination Records Collection","1971-09-07",
         "Non-CIA Employment, pp. 1–2; entries for the Navy, March of Time and Time, Inc.",A),
        ("fbi","https://vault.fbi.gov/everette-hunt/Everette%20Hunt%20Part%2001%20%28Final%29/",
         "Everette Hunt, part 1: European Recovery Program inquiry",
         "Guy Hottel, FBI","FBI Records: The Vault","1948-08-13",
         "Case 124-198, Washington report, section on the State Department Passport Division; February 1943 LIFE entry.",A),
        ("brown","https://www.brownalumnimagazine.com/articles/2007-03-20/the-man-who-knew-too-much",
         "The Man Who Knew Too Much",None,"Brown Alumni Magazine","2007-03-20",
         "Career paragraph on Brown, wartime military service and OSS in China.",B),
        ("motion","https://findingaids.loc.gov/repositories/5/archival_objects/481989",
         "The March of Time Volume 8, 1941/42 no. 5, 1942","Library of Congress",
         "Motion Picture Copyright Descriptions Collection, Class M","1942",
         "Box 125, copyright registration MP 12037, identifying Time, Inc. as claimant.",A),
        ("college","https://colgateathletics.com/Pdfs/football/2007/9/30/Hall%20of%20Honor.pdf",
         "Colgate Athletic Hall of Honor: Ellery C. Huntington, Jr.","Colgate Athletics",
         "Colgate University",None,"Ellery C. Huntington, Jr. entry, inducted September 8, 1995; coaching in 1920 and 1921.",B),
        ("entry210","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf",
         "Records of the Office of Strategic Services, Entry 210","National Archives",
         "National Archives",None,"Entry 210, Box 273, WN#12595; Colonel Ellery C. Huntington, Jr.'s wartime report.",A),
    )
    sources = [index, *(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)]
    sources[1]["document_number"] = "104-10120-10356"
    sources[-1]["archival_identifier"] = "RG 226, Entry 210, Box 273, WN#12595"
    organizations = [
        organization(P+"navy","United States Navy","military service","military",
                     organization_id="3960fa8e-a551-56cf-8305-b2b9e4961b9d",aliases=["U.S. Navy","Navy"],
                     normalization_notes="Existing canonical organization reused; the source wording Navy is preserved on the affiliation."),
        organization(P+"time","Time, Inc.","magazine publisher","journalism_and_media",
                     organization_id="a33daa04-06e0-5837-86e2-daf4909b1e45",aliases=["Time Inc."],
                     normalization_notes="Existing canonical publisher reused. Source wording such as Time magazine remains on each affiliation; magazine titles are not silently substituted for the employer."),
        organization(P+"march","The March of Time","newsreel program","journalism_and_media",
                     normalization_notes="The Library of Congress registers Time, Inc. as claimant of a 1942 installment. The biographic profile names the program and does not identify a separate legal employer for this job."),
        organization(P+"colgate","Colgate University","university",city="Hamilton",state_or_region="New York"),
    ]
    affiliations, claims, people, attempts = [], [], [], []

    def add(k,p,org,as_found,role,kind,quality,start,end,precision,statement,evidence,timing,refs):
        affiliations.append(dict(key=P+k,person_id=p,organization_key=P+org,
                                 organization_name_as_found=as_found,role_title=role,relationship_type=kind,
                                 employer_name_status="named" if kind=="employment" else None,
                                 start_date=start,end_date=end,date_precision=precision,
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                                 claim_confidence="high",source_quality=quality,publication_status="published",
                                 research_notes=timing))
        claims.append(dict(key=P+k+"-claim",person_id=p,affiliation_key=P+k,claim_type="other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=evidence,identity_match_assessment=IDENTITIES[p],
                           temporal_assessment=timing,match_notes=IDENTITIES[p],
                           claim_confidence="high",source_quality=quality,publication_status="published",
                           sources=[dict(source_key=P+"index",support_type="context_only"),
                                    *(dict(source_key=P+s,support_type="supports" if support else "context_only")
                                      for s,support in refs)]))

    add("navy-service",HUNT,"navy","US Navy","Ensign","military_assignment",A,"1940","1942","Reported years",
        "Hunt's official career profile lists his earlier service as a U.S. Navy ensign from 1940 to 1942.",
        "The Non-CIA Employment table lists the Navy service before his civilian scriptwriting and correspondent work.",
        "This is the earlier Navy pathway. It is not the later Army/OSS appointment or an employer.",
        (("bio",True),("brown",True)))
    add("script",HUNT,"march","The March of Time","Scriptwriter","employment",A,"1942","1943","Reported years",
        "Hunt worked as a scriptwriter for The March of Time in 1942–43.",
        "His official career profile names the program and job. A contemporary copyright record places the film series under Time, Inc.",
        "The reported years fall between Navy service and the later OSS posting. Exact tenure dates and the last civilian job before his Army service are not established.",
        (("bio",True),("motion",False)))
    add("life",HUNT,"time","LIFE Magazine","War correspondent","employment",A,"1943-02-20",None,
        "Documented February 20, 1943; employment endpoints unknown",
        "Hunt was a LIFE staff war correspondent in 1943, employed by Time, Inc.",
        "The FBI's summary of the State Department record identifies him as a LIFE staff correspondent in February 1943; his official career profile names Time, Inc.",
        "The record dates documentary confirmation, not when he was hired or left. This was after Navy service and before the documented OSS posting; any later civilian job remains open.",
        (("fbi",True),("bio",True)))
    add("coach",HUNTINGTON,"colgate","Colgate","Head football coach","employment",B,"1920","1921",
        "Two documented seasons; contract endpoints unknown",
        "Ellery C. Huntington Jr. was Colgate's head football coach in the 1920 and 1921 seasons.",
        "Colgate's Athletic Hall of Honor explicitly dates the appointment to those seasons. The OSS finding aid independently identifies the colonel and uses the junior suffix.",
        "The seasons long predate his OSS service. Neither the immediate predecessor nor the last civilian employer before wartime service is established.",
        (("college",True),("entry210",False)))

    for p,row,box,number,query,notes,next_step,variants,n in (
        (HUNT,11,357,3,"Everette Howard Hunt Jr.; CIA biographic profile, State Department career evidence recounted by FBI, Brown and March of Time",
         "Verified earlier civilian scriptwriting for The March of Time and LIFE correspondence for Time, Inc., distinct from Navy and the later Army-to-OSS pathway. No last civilian employer is inferred.",
         "Find the original Army appointment, last civilian job and dated OSS acceptance before asserting the transfer day or treating specific press work as the final civilian job.",
         [],5),
        (HUNTINGTON,43,358,2,"Ellery C. Huntington Jr.; relative suffix, Colonel grade, NARA Entry 210 and Colgate staff chronology",
         "Verified the junior man's two Colgate coaching seasons. Standalone corporate and law partnership notices need item-level review before adding those claims.",
         "Check dated Equity Corporation, National Postal Meter and Satterlee & Canfield records, then see whether the original jacket documents COI or Army entry and the last civilian position.",
         ["Ellery C. Huntington Jr."],3),
    ):
        action = f"Review Box {box}. {next_step}"
        people.append(dict(person_id=p,identity_status="high_confidence",identity_evidence=IDENTITIES[p],
                           name_variants=variants,research_status="documented_prewar_employer_found",
                           archival_review_priority="medium",manual_review_required=True,next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=p,source_adapter="manual_primary_source_review",
                             attempt_number=number,started_at=DATE+"T03:04:00-05:00",completed_at=DATE+"T03:08:00-05:00",
                             query_text=f"Printed p. 221/{row}: {query}.",query_variant_type="official_career_chronology",
                             outcome="source_reviewed",sources_reviewed=n,research_notes=notes,next_action=action,
                             research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 221 opening reviewer",sources=sources,
                organizations=organizations,person_updates=people,research_attempts=attempts,
                affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
