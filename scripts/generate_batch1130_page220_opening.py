"""Replay the opening documentary research on index page 220."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1130-p220-opening-"
HULSE = "913e5c72-5822-53b3-ae6f-7990dac202ff"
HUGHSON = "f15fe340-8a52-5495-96b3-7f5fc71e2d6d"
OUTPUT = ROOT / "research/evidence-page220-opening_batch-1130_2026-11-30.json"
IDS = {
    HULSE: "The distinctive indexed Frederick S. Hulse agrees with Frederick Seymour Hulse in the academy memoir and the University of Georgia project history; both explicitly link the same anthropologist to OSS.",
    HUGHSON: "A 1931 city directory uses the distinctive M. Allene Hughson form, and a 1934 aviation magazine records Allene Hughson near Sacramento. The shorter form and California continuity are suggestive but do not confirm that the trained pilot was the person listed by OSS.",
}


def build():
    index = dict(official()[0],key=P+"index",access_date=DATE,
                 archival_identifier="RG 226, Entry A1-224, Boxes 356–357",locator="Printed p. 220, rows 27 and 43")
    materials = (
        ("nas","https://www.nasonline.org/wp-content/uploads/2024/06/hulse-frederick.pdf",
         "Frederick Seymour Hulse: A Biographical Memoir","Eugene Giles","National Academy of Sciences / National Academies Press","1996",
         "Printed pp. 180–181, earlier teaching, Irene excavation, Georgia state supervision and 1942 entry into OSS",B),
        ("uga","https://archaeology.uga.edu/sites/default/files/2022-02/uga_lab_series_105.pdf",
         "Archaeological Excavations at the Irene Site, Volume II","Mark Williams","University of Georgia",None,
         "Printed p. 24, personnel biography and field notes; dates are narrower than the memoir's recollection",B),
        ("rg69","https://www.archives.gov/research/guide-fed-records/groups/069.html",
         "Records of the Work Projects Administration (Record Group 69)","National Archives and Records Administration",
         "National Archives and Records Administration",None,
         "Section 69.1 for the WPA's former and later names; the guide gives no personnel appointment for Hulse",A),
        ("aviation","https://www.ninety-nines.org/pdf/newsmagazine/193405.pdf",
         "The Ceiling Was About 800","Ruth Marshall Rueckert","The Ninety-Nines, vol. I, no. 7","1934-05",
         "Bay Cities Chapter account of the March meeting; Allene Hughson logging solo flight time toward a license",C),
        ("sf","https://ldsgenealogy.com/CA/books/Polks-Crocker-Langley-San-Francisco-city-directory-1931-part-247.htm",
         "Polk’s Crocker-Langley San Francisco City Directory, 1931","R. L. Polk & Co.",
         "R. L. Polk & Co.; digital transcription","1931","Hughson surname block, M. Allene; no occupation given",C),
        ("sacto","https://goldennuggetlibrary.sfgenealogy.org/sc42_34.pdf",
         "Sacramento City Directory, 1942","City directory compiler",
         "Golden Nugget Library / SF Genealogy","1942",
         "Printed p. 52, Hughson surname block; no job is listed in Allene's entry",C),
    )
    sources = [index, *(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)]
    orgs = [
        dict(key=P+"uw",organization_id="594f9bda-f97b-5210-9d92-b622487fbf34",canonical_name="University of Washington",
             historical_name="University of Washington",organization_type="university",
             sector="academia_and_research",city="Seattle",state_or_region="Washington",country="United States"),
        dict(key=P+"wpa",organization_id="86c97558-d99b-52e9-808b-5ed74a87536a",canonical_name="Works Progress Administration",
             historical_name="Works Progress Administration (WPA)",aliases=["WPA","Work Projects Administration"],
             organization_type="federal relief and public works agency",sector="federal_government",
             country="United States",active_dates="1935-1943",
             normalization_notes="Established as the Works Progress Administration in 1935; renamed Work Projects Administration in 1939. The cited period name is retained per affiliation."),
    ]
    roles = (
        ("uw","uw","University of Washington","Acting instructor in anthropology","1936",None,"Seattle","Washington",
         "Hulse began teaching anthropology at the University of Washington in autumn 1936 as an acting instructor.",
         "The academy memoir describes the formal acting appointment as a one-year replacement. The project history gives a broader 1936–38 span, so an end year is not assigned. Do not confuse this appointment with his postwar return.",
         "Start year reported; exact end differs between accounts",(("nas",True),("uga",True))),
        ("irene","wpa","Works Progress Administration","Physical anthropologist, Irene Mound project",None,None,
         "Savannah","Georgia",
         "Hulse held an earlier role on Georgia's WPA Irene Mound excavation and contributed to the 1941 project report.",
         "The memoir reports a start in late 1938; the project history finds him in the notes in 1939 and questions the longer remembered tenure. A 1941 publication does not mean he was still on site at that date.",
         "Reported late 1938 start; documented association in 1939; no accepted tenure endpoints",(("nas",True),("uga",True),("rg69",False))),
        ("supervisor","wpa","Work Projects Administration","State project supervisor",None,None,"Atlanta","Georgia",
         "The academy memoir identifies Hulse as a state supervisor of Work Projects Administration projects based in Atlanta before his OSS service.",
         "The source places this promotion after the Savannah work and before his 1942 OSS service. Exact appointment and departure dates and whether there was an intervening role are not established.",
         "Reported late pre-OSS sequence; exact dates unknown",(("nas",True),("uga",False),("rg69",False))),
    )
    affiliations, claims = [], []
    for k,org,found,role,start,end,city,region,statement,timing,precision,refs in roles:
        affiliations.append(dict(key=P+k,person_id=HULSE,organization_key=P+org,organization_name_as_found=found,
                                 relationship_type="employment",employer_name_status="named",role_title=role,
                                 start_date=start,end_date=end,date_precision=precision,city=city,state_or_region=region,
                                 country="United States",pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                                 source_quality=B,claim_confidence="high",publication_status="published",research_notes=timing))
        claims.append(dict(key=P+k+"-claim",person_id=HULSE,affiliation_key=P+k,claim_type="other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=timing,identity_match_assessment=IDS[HULSE],
                           temporal_assessment=timing,match_notes=IDS[HULSE],source_quality=B,claim_confidence="high",
                           publication_status="published",sources=[dict(source_key=P+"index",support_type="context_only"),
                           *(dict(source_key=P+s,support_type="supports" if v else "context_only") for s,v in refs)]))
    people, attempts = [], []
    for row,box,pid,status,identity,variants,query,notes,action in (
        (43,357,HULSE,"documented_prewar_employer_found","high_confidence",["Frederick Seymour Hulse"],
         "Frederick S. and Frederick Seymour Hulse; OSS and earlier anthropology: WPA, Irene and University of Washington",
         "Employer roles are documented independently from the exact agency transition. The two accounts disagree on some earlier dates.",
         "Find an appointment or transfer form to date the change from WPA to OSS and confirm the disputed teaching and excavation endpoints."),
        (27,356,HUGHSON,"needs_identity_review","probable",[],
         "M. Allene and Allene Hughson; California directories, aviation training and early work",
         "The aviation account describes flight hours toward a license, not an employer, commercial license, formal school enrollment or OSS recruitment. The directory entries supply no job.",
         "Find a pilot certificate, signed wartime record or employment information corroborating the full name before publishing the aviation lead."),
    ):
        action = f"Review Box {box}. " + action
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=IDS[pid],name_variants=variants,
                           research_status=status,manual_review_required=True,archival_review_priority="medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             query_text=f"Printed p. 220/{row}: {query}.",query_variant_type="page220_documentary_and_employer_sources",
                             started_at=DATE+"T02:45:00-05:00",completed_at=DATE+"T02:49:00-05:00",outcome="source_reviewed",
                             sources_reviewed=4,research_notes=notes,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 220 documentary reviewer",sources=sources,
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
