"""Save documentary and unresolved first reviews on printed page 228."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT
from scripts.generate_batch1138_page228_army import C, DATE, material as army_material

P = "b1138-p228-closing-"
OUTPUT = ROOT / "research/evidence-page228-closing_batch-1138_2026-11-30.json"
U, M, Q = "unresolved", "ambiguous", "probable"
R, I = "requires_archival_review", "needs_identity_review"
THAI = "fda254dc-2554-5e12-978e-b77e9916cdd9"

# Query variants, bounded result, and the concrete missing item needed next.
HOLDS = (
    (2,368,"9bd95c03-ea5a-5755-b7b3-5172709b2a66",U,R,
     "Charles K.H. Jacques, Charles K H Jacques, Charles Jacques; adjutant and WWII intelligence records",
     "No reviewed discovery bridges the compound initials and Adjutant to a dated wartime unit or a civilian role. Adjutant is not an employer or definitive rank.",
     "Find the signed expansion of K.H., nationality, and dated adjutant posting before assigning a service.",()),
    (5,368,"17688e74-e62f-5be9-a1f2-f7b81d7d9f3f",Q,I,
     "Tracy Jaeckel; Army field, Princeton/Olympic histories, legal profession, Fencers Club and dated institutional documents",
     "No exact pinned Army field hit. A fencing memorial and institutional Olympic history identify a plausible namesake. The memorial describes work with the Fencers Club; it gives no OSS link. A 1949 letter is postwar, and club representation is not proof of paid employment.",
     "Match the signed field or pre-service legal details to the fencer in the original file; then check contemporary law directories and practice dates.",("army","fencing","ivy","unt")),
    (6,368,"c8a47d45-97e3-507c-ae94-1211798cd96c",M,I,
     "James E Jaeger and James Jaeger; OSS, WWII service, radio directory and named employer",
     "Later directory and biographical leads do not independently verify both the E. initial and this wartime filing. No earlier employment is assigned.",
     "Obtain the full signed middle name, period locality and a dated wartime assignment before testing civilian sources.",()),
    (8,368,"0cdf3213-13c5-5af0-aa3f-51321e63d824",M,I,
     "Robert Jaffe and Robert Jaffee; exact field, Office of Strategic Services, wartime Japanese-related discovery and prewar work",
     "No exact Army field hit. The index separately lists Robert Jaffee without a field, and generalized wartime subject hits do not identify this Robert Jaffe. No merge or occupation is supported.",
     "Inspect both Box 368 file covers. Compare this printed field and another dated service or civilian identifier.",("army",)),
    (9,368,"48849341-7229-50cc-b75d-09a370e4b021",M,I,
     "Robert Jaffee, Robert Jaffe; wartime employment and military sources, arts-related and later public-record discovery",
     "The arts reference concerns other Jaffee names and does not identify Robert Jaffee. The adjacent Jaffe entry has a protected field; this entry does not. No merge or transfer of work history is made.",
     "Obtain the signed original spelling and full name or appointment for this filing and compare the two covers.",()),
    (10,368,"5d0c4ee7-3d07-5948-8df7-7512a3719cc4",M,I,
     "Betty Jean Jaggers, Betty Jaggers; wartime civilian work and period newspaper/archival search",
     "A family-history hit is unverified, names a very young namesake in 1939, and does not support a workplace or bridge the OSS identity.",
     "Identify the signed name, age or recruiting office and a dated prior role in the file; do not transfer work of another Jaggers.",()),
    (12,368,"a1084008-be19-5115-9504-a1fb8693f505",Q,I,
     "Edwin C Jahn and Edwin Clarence Jahn; civilian OSS, prewar forestry authorship, Syracuse forestry appointment and wartime research",
     "The 1937 Journal of Forestry article documents a wood-chemistry researcher with the exact initials. It supplies no link to this OSS entry; his research, teaching and school are not assigned to the index profile.",
     "Compare the original civilian recruiting form and signed full name with the forestry appointment and a dated assignment.",("forestry",)),
    (14,369,"1dd36749-e21c-5813-b288-366974ede900",U,R,
     "Otto H Jakes, Otto Jakes; civilian directory, wartime service and obituary discovery",
     "The reviewed exact and shorter-name discoveries give no match between the H. initial, wartime service and a dated workplace.",
     "Read the full signed middle name and confirm locality and branch before attaching a namesake's role.",()),
    (15,369,"6e2e040b-ac6b-54ff-aaaa-43d534e99f2c",M,I,
     "Staff Sergeant Milan A Jaksic, Milan Jakšić and Jaksich; Army exact field and wartime roster discovery",
     "No exact Army field hit. Alternative spellings are search leads only; present-day and overseas namesakes do not establish the printed grade, A. initial and field.",
     "Verify original spelling, field and branch in Box 369, then locate the dated enlisted personnel record or employment form.",("army",)),
    (18,370,"dc848aee-b4f1-5a81-a621-3c1ed3fd8e80",U,R,
     "Lieutenant James J Jamasky and James Jamasky; OSS, dated officer rosters and civilian employer",
     "No reviewed officer discovery links the exact name and second-lieutenant grade to this short field. It was not treated as an enlisted serial.",
     "Obtain the dated commission, branch and correct field type before assessing a previous assignment.",()),
    (20,369,"581a101d-60db-533a-ad56-c247024342ce",M,I,
     "Cynthia James; exact name, Office of Strategic Services, 1940s wartime civilian work and period publications",
     "The broad WWII and modern namesake hits do not identify a dated appointment or civilian occupation. The index lacks a printed middle initial or field.",
     "Find the signed full name and a recruiting office or period locality before comparing civil work records.",()),
    (21,369,"8d9fb33f-2bcb-5af7-9b16-f2e25717744c",M,I,
     "Captain Donovan E James and Donovan James; optional padded Army field, officer and wartime obituary leads",
     "No optional padded Army hit. Reversed-name and O'Donovan references do not match the indexed first name, initial and captain's appointment.",
     "Locate the captain's signed name and dated commission, and confirm the original seven-character field type.",("army",)),
    (22,369,"9a2273a3-5ff9-56e2-87d4-0344ccc7d9ff",M,I,
     "Everett F James and Everett James; wartime service, public rosters and period employment",
     "The reviewed historical namesakes do not independently connect the F. initial to this OSS filing and a dated civilian role.",
     "Obtain the full middle name and a signed locality or personnel assignment, then resolve the service and cemetery leads.",()),
    (23,369,"72a8d86c-9e43-5a40-af73-b8f782a4fd9e",U,R,
     "Lt. Floyd Rigg James Jr., Floyd R James Jr.; wartime commission, archival years and California civilian work",
     "An exact-looking family tree is discovery only. No reviewed appointment connects the complete name and Junior suffix to the printed lieutenant entry or an employer.",
     "Match the signed suffix and dated commission to an officer roster; look for a prior occupation statement or city directory after that match.",()),
    (24,369,"880c7b6d-124f-5ad7-b277-ce05cc7b9aad",M,I,
     "Harold R James; WWII bombardment group and other service leads, pre-service occupational search",
     "A bomber-group lead has the same middle initial but no verified field and OSS linkage. Neither that unit nor its assignments are attributed.",
     "Read the original field type and full signature and compare them with an original posting or transfer order.",()),
    (28,369,"4c7627c2-2e6e-5032-9d06-1ca02a7f3e29",M,I,
     "Leonard R James and Leonard James; exact Army field, WWII occupation and military obituary leads",
     "No exact Army field hit. Uncorroborated same-name websites and cemetery results do not identify the OSS filing or give a securely linked earlier role.",
     "Confirm the signed full name, protected field and branch in the original; then query wartime military and occupation records.",("army",)),
    (29,369,"8ff117fd-404e-5894-bd59-a9364188f503",M,I,
     "Michael James; official OSS, wartime military sources and historical intelligence studies",
     "The broad name search brings up general OSS histories and unrelated Michael James references. The short field alone does not support a branch, unit or named employer.",
     "Identify the original field type, full signed name and a dated service or recruiting entry to separate the namesakes.",()),
    (34,369,"d88f3cab-d6fb-57f8-9cf2-aa13d554c097",M,I,
     "Jane Jameson; civilian government work, wartime newspaper, obituary and institutional records",
     "A period Oregon newspaper discovery could not be opened in the research tool, and no accessible authority links that Jane Jameson or any namesake to this filing.",
     "Read the signed full name and wartime recruiting location; revisit period newspapers with those discriminators.",()),
    (36,369,"701eb9d5-2355-57df-83ef-7ca5d573e798",M,I,
     "Victor L Jameson and Victor Jameson; exact Army field, WWII and wartime naval discovery",
     "No exact Army field hit. Naval and later-war namesakes were not joined by the L. initial and protected field. No unit is assigned.",
     "Verify the field and branch, then inspect a dated muster or civilian-history form.",("army",)),
    (38,369,"adfeef2a-8f1b-57c5-b3c8-ffef1d327c9d",U,R,
     "Edna V Jamieson, Edna Jamieson; period papers and Smithsonian archival correspondence discovery",
     "The Smithsonian finding aid did not substantiate the name. General newspaper hits omit the V. initial or offer no period link to this indexed entry.",
     "Find the signed middle name and appointing office; recheck correspondence and employer directories on that basis.",("kent",)),
    (39,369,"93baea7a-6766-519e-9a87-53aab39a97ff",Q,I,
     "Rovilla H Jamieson, Rovilla Jamieson; wartime civilian work and contemporaneous personal record search",
     "The exact name occurs in a published obituary, but only as family context. That mention does not identify this person's own wartime service or earlier workplace.",
     "Find her independently signed wartime intake record and a dated occupation or school record. Do not transfer another person's service.",("jamieson-obit",)),
    (40,369,"9e67ed01-fe5e-5b8e-8851-a506499bb876",U,R,
     "Sara A Jamieson, Sara Jamieson; historical occupation and wartime civilian records",
     "No reviewed discovery corroborates the A. initial, a period workplace and the filing. Similar forms of the first name are not corrections.",
     "Obtain the signed spelling, recruiting locality and a dated prior role or personnel-history form.",()),
    (42,370,"d5d399ca-e66c-5798-8da5-446c12206f54",M,I,
     "Joe C Jamison and Joseph C Jamison; optional padded field, wartime service and earlier occupation",
     "No optional padded Army hit. Wartime roster search does not bridge Joe to Joseph or join a dated service entry to the field.",
     "Check the original given name and field type and obtain a branch and dated assignment before matching work.",("army",)),
    (45,370,"9c74bb04-6646-58e2-b695-57739805d6a3",M,I,
     "Frank J Jancar Jr. and Frank Jancar; optional padded field, family-name disambiguation and prewar work",
     "No optional padded Army hit. An obituary mentions two similarly named people distinguished by suffix, but it does not establish this entry's wartime identity or prior employment.",
     "Compare the signed suffix and unmodified field to the dated military or civilian record; leave both namesakes separate until verified.",("army","jancar")),
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 368–370",
             locator="Printed p. 228, individual row and box"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact and separately labeled padded no-hit comparisons"),
    ]
    details = (
        ("fencing","https://www.fencingarchive.com/wp-content/uploads/magazines/af/AF%20Vol%2021%20Num%201%20-%201969-09.pdf#page=5",
         "Tracy Jaeckel: The Ambassador","Alex Solomon","American Fencing","1969-09",
         "Physical p. 5, printed p. 7; account of his fencing career and work for the club; identity candidate only",C),
        ("ivy","https://ivyleague.com/sports/2017/7/28/history-olympics-Ivies-in-Berlin-Recap-1936.aspx",
         "Ivies in Berlin: 1936 Olympic Games","Ivy League","Ivy League",None,"The fencing roster lists Tracy Jaeckel with Princeton",B),
        ("unt","https://texashistory.unt.edu/ark:/67531/metapth1341697/",
         "Letter from Tracy Jaeckel to Jeane Bertig Kempner, April 5, 1949","Tracy Jaeckel","University of North Texas Libraries","1949-04-05",
         "Catalog record and letter, Kempner Family Papers; strictly postwar, candidate context only",B),
        ("forestry","https://doi.org/10.1093/jof/35.12.1102",
         "Research and Developments in the Chemical Utilization of Waste Wood","Edwin C. Jahn","Journal of Forestry","1937-12",
         "Volume 35, issue 12, pp. 1102–1105; byline and abstract; candidate context only",C),
        ("kent","https://sova.si.edu/record/aaa.kentrock/contents",
         "Rockwell Kent papers, circa 1840–1993, bulk 1935–1961",None,"Archives of American Art, Smithsonian Institution",None,
         "Series-level finding aid; no verified Edna V. Jamieson link",B),
        ("jamieson-obit","https://www.washingtonpost.com/archive/local/1982/05/11/ballard-jamieson-64/11a981a8-c4fe-4d49-ab07-29e18810d7d9/",
         "Ballard Jamieson, 64",None,"The Washington Post","1982-05-11","Exact-name mention only; not evidence of employment",C),
        ("jancar","https://www.washingtonpost.com/archive/local/2009/05/05/obituaries/cef352c4-cdb3-4b21-9b94-a9b578af9252/",
         "Obituaries, May 5, 2009",None,"The Washington Post","2009-05-05","Jancar subsection; suffix disambiguation only",C),
        ("reynolds","https://assets.cambridge.org/97805218/36012/frontmatter/9780521836012_frontmatter.pdf#page=7",
         "Thailand's Secret War: The Free Thai, OSS, and SOE During World War II","E. Bruce Reynolds","Cambridge University Press","2005",
         "Front matter, printed p. x (physical p. 7); caption to fig. 2, dated December 1942 photo",C),
        ("thai-roster","https://vajirayana.org/ไทยกับสงครามโลกครั้งที่-๒/ภาคสอง-ระหว่างสงคราม/รายชื่อนักเรียนไทยในอเมริกาซึ่งได้สมัครเข้าร่วมงานต่อต้านญี่ปุ่น-คณะเสรีไทยในอเมริกา",
         "Thailand and World War II: Thai Students in America Who Volunteered for the Free Thai", "Direk Jayanama",
         "Vajirayana Digital Library",None,"Part II wartime appendix, Thai-language list no. 21 and note on Legation provenance",B),
    )
    sources.extend(dict(army_material(*line),key=P+line[0]) for line in details)
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in HOLDS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T05:21:00-05:00",completed_at=DATE+"T05:32:00-05:00",
                             query_text=f"Printed p. 228/{row}: {query}.",
                             query_variant_type="page228_individual_case_review",outcome="source_reviewed" if refs else "no_result",
                             sources_reviewed=1+len(refs),research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    identity = ("The published caption to a December 1942 Thai Legation photograph names Nitthiphat Chalichan and gives the form "
                "Nithipatna Jalichandra, closely matching the distinctive indexed Nithipatana Jalichandra. The separate Thai-language "
                "roster derived from the Washington Legation's list identifies the corresponding Thai name among the student volunteers.")
    action = "Review Box 369 and Thai Legation files for his school, student dates, Free Thai appointment and date and nature of any OSS relationship."
    people.append(dict(person_id=THAI,identity_status="high_confidence",identity_evidence=identity,
                       name_variants=["Nithipatna Jalichandra","Nitthiphat Chalichan","นิธิพัฒน์ ชาลีจันทร์"],
                       research_status="needs_temporal_review",next_action=action,manual_review_required=True,archival_review_priority="high"))
    attempts.append(dict(key=P+"attempt-17",person_id=THAI,source_adapter="manual_primary_source_review",attempt_number=1,
                         started_at=DATE+"T05:22:00-05:00",completed_at=DATE+"T05:32:00-05:00",
                         query_text="Printed p. 228/17; Jalichandra, Chalichan and Thai-script variants; legation photo and student volunteer list; official and university discovery.",
                         query_variant_type="variant_and_primary_roster_chronology",outcome="source_reviewed",sources_reviewed=3,
                         research_notes="Wartime student volunteer identity is supported. The roster names no educational institution. The dated photo is wartime context and not an individual OSS intake or payroll record.",
                         rejection_reasons="No school, named employer, precise role in the movement, or exact OSS sequence established.",
                         next_action=action,research_agent_version=P+"v1"))
    affiliation = P+"thai-student"
    timing = ("The list identifies him as a Thai student in the United States when he volunteered for the Free Thai. "
              "The December 1942 photo supplies wartime context; the sources do not give his institution, dates of study, or exact OSS accession.")
    aff = dict(key=affiliation,person_id=THAI,role_title="Thai student in the United States",relationship_type="student",
               date_precision="At wartime volunteering; study dates unknown",country="United States",
               pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="high_confidence",
               claim_confidence="medium",source_quality=B,publication_status="publish_qualified",research_notes=timing)
    claim = dict(key=affiliation+"-claim",person_id=THAI,affiliation_key=affiliation,claim_type="other_pre_oss_affiliation",
                 claim_text="Jalichandra was listed among Thai students in the United States who volunteered for the Free Thai.",
                 evidence_paraphrase="The Thai-language nominal list records him by name as entry 21. The photograph caption supplies two Romanized forms.",
                 identity_match_assessment=identity,match_notes=identity,temporal_assessment=timing,
                 claim_confidence="medium",source_quality=B,publication_status="publish_qualified",
                 sources=[dict(source_key=P+"thai-roster"),dict(source_key=P+"reynolds"),
                          dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 228/17, Box 369")])
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 228 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts,affiliations=[aff],claims=[claim])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
