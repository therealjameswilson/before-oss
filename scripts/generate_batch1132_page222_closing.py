"""Record the 29 remaining page-222 first reviews."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1132-p222-closing-"
OUTPUT = ROOT / "research/evidence-page222-closing_batch-1132_2026-11-30.json"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
M, U, Q, H = "ambiguous", "unresolved", "probable", "high_confidence"
HUSSEY = "6b3019fb-f45c-53d7-bec8-9333e2af04ba"
HUSSEY_ID = ("The exact distinctive name Nolen L. Hussey appears in two contemporary Providence directories, "
             "including an employer entry and an alphabetical name entry. The Rhode Island veterans register "
             "separately identifies a Nolen Hussey with Air Force service. No original OSS start date is reported.")

ROWS = (
    (2,358,"59d46376-47a5-5022-a41c-8f9903956297",M,I,"Paul E. Hurlbut, Hurlbert; protected Army comparison and wartime work",
     "No exact field hit in the surviving Army comparison. Neither a nearby surname nor a name-only finding connects a civilian role to Paul E.",
     "Identify the service or filing field, full middle name and wartime locality in Box 358.",("army",)),
    (3,359,"e0b0888d-43e9-5603-b4dc-d602dc24a640",M,I,"First Lieutenant Frank E. Hurley, Francis E. Hurley; wartime records",
     "Related given names and other initials in WWII rosters do not establish that the short private field refers to their bearer. Frank is not expanded to Francis.",
     "Find an appointment date and service branch to test the protected field and prior employer.",()),
    (4,359,"bbf58cd5-9290-567e-abff-9b9f73c28d3d",Q,I,"Henry F. Hurley; exact padded Army match and 1944 War Production Board register",
     "The September 6, 1942 Army row matches the protected field and name. The 1944 register lists a same-name War Production Board administrative officer, but it does not link the Army row to that appointment or establish a pre-OSS sequence.",
     "Find the signed Army and OSS record and a War Production Board appointment or transfer notice before publishing the named agency or the broad legal occupation.",("army","register")),
    (6,359,"cb225d10-cb54-582b-8b2a-9af0a6a23f9e",M,I,"Second Lieutenant William P. Hurley; seven-digit comparison and officer rosters",
     "The padded field produced no exact hit in the surviving Army file. The similar wartime lieutenant and captain search results have different middle initials.",
     "Use a dated commission and branch records to establish a predecessor.",("army",)),
    (11,359,"b545c339-7034-5f95-b136-98588a3e0019",M,I,"Captain Ralph N. Huse; seven-digit comparison and WWII service",
     "The padded field did not match a surviving Army row. A same-name biographical discovery supplies no second corroborator for the captain's original service or employment.",
     "Check whether the field is Army, naval, or internal and obtain the complete name and wartime posting.",("army",)),
    (12,359,"d676ecb7-9dbf-52e2-adb9-dd5ccdd9d0f4",Q,I,"Robert S. Huse Jr.; short field, wartime rosters and prewar occupation",
     "The Memorial Parc Housen index includes a Robert S. Huse but does not give the suffix or link this field. The separate Robert W. Huse aviation material is not assigned.",
     "Check the original signature, military unit and the provenance of the short numeric field.",("housen",)),
    (13,359,HUSSEY,H,"documented_prewar_employer_found","Nolen L. / Nolen Hussey; Providence directories and state veteran register",
     HUSSEY_ID+" The 1940 firm entry and the 1942 person entry state the same representative role.",
     "Find the wartime personnel file to establish any gap, later employer and the exact transition into military or OSS service.",("1940","1942","rhode")),
    (15,359,"c78b7093-84c0-59de-b77f-73f4c50e300a",U,R,"E. Eugene Hussion, Eugene Hussion and Edward Eugene Hussion; wartime work",
     "The WPA discovery indexes an Edward J. rather than E. Eugene; state and service returns do not establish a signed expansion. None identifies this person's earlier job.",
     "Obtain a signed given name and dated department or workplace before introducing an expanded form.",()),
    (17,359,"c6344102-a3e3-5988-a102-424de2682cc2",M,I,"John G. W. Husted, with and without Jr.; family papers and wartime sources",
     "The New York State Library has Husted family papers, including an older John in the correspondence. The later LoC society file uses Jr.; it is not evidence that the ungraded OSS line is the junior man or of a pre-OSS job.",
     "Compare the wartime birth year and signed suffix in the OSS file and original collection before assigning either career.",("husted","hustedloc")),
    (18,359,"a9dd587a-cc29-5770-bd27-5d3be42f285f",M,I,"Maxine L. Huster; wartime employment and shortened-name variants",
     "Same-surname discoveries with other initials do not establish this Maxine L., and family-name associations do not supply a prior job.",
     "Find a full or earlier surname and wartime department in the original file.",()),
    (19,359,"69a89657-c1cc-5ab4-a861-d58087a6040f",M,I,"Frank U. Huston and Frank V. Huston; separate Box 359 records",
     "The middle letters differ and the Frank U. entry omits the rank and protected field found on the Frank V. entry. Prior research for Frank V. is not transferred to Frank U.",
     "Read both signed filing covers or a documented cross-reference before treating the entries as an alias.",()),
    (21,359,"5dc4bb3f-5279-54e3-83ef-9cbf087e2c9d",U,R,"Milburn N. Huston / Houston; wartime occupations and service",
     "Nearby names and different given names did not yield a dated job or a signed variant for Milburn N. The short field is not independently typed.",
     "Identify the short field's purpose, branch and wartime locale in the original dossier.",()),
    (22,359,"ea946aba-3baf-50ce-b319-4febc4483db6",H,T,"Philip S. Huston; Hoover September 1943 memorandum and communications assignment",
     "The wartime memorandum lists the distinctive full indexed form in an OSS communications posting, with captain as the memorandum's grade. The adjacent lines about active duty and earlier COI service concern another officer, not Huston.",
     "Examine the officer dossier and communications assignment order for the date and his previous unit or employer.",("philip",)),
    (23,359,"7c3d6c92-754a-5cbb-a980-20b53d66ceeb",M,I,"Lt. Col. Aubrey D. Hutcheson; commissioned rosters and earlier work",
     "Search discoveries do not combine the rank, the D. initial and a period appointment. The evidence does not authorize a branch, exact role or employer.",
     "Seek original appointment dates or the full middle name in Box 359.",()),
    (24,359,"9102ec1f-7f73-5b47-ad62-a7897fd137d4",U,R,"Guy C. Hutcheson / Hutcheon; wartime records and occupation",
     "The shortened-name results do not connect an earlier role to the C. initial or this wartime listing.",
     "Find signed spelling, grade and employer record before comparing the variant names.",()),
    (26,359,"46a8f203-f1bc-5cac-ab7c-3899eb165e3f",M,I,"Leslie W. Hutcheson; protected Army lookup and civilian work",
     "The eight-digit field did not match a surviving Army entry. Nearby Leslie names with different surnames or initials are not accepted.",
     "Check field accuracy and underlying service papers; a bulk nonhit is not proof against Army service.",("army",)),
    (27,359,"061df65e-373a-5d9d-855b-a6ec70e577f9",U,R,"Marjory Weld / Marjorie Weld Hutcheson; wartime civilian work",
     "A wartime Scottish newspaper mentions a Marjory Hutcheson without the Weld name or an OSS link. It does not identify the indexed person, and the printed spelling is retained.",
     "Find her full signed name and wartime office in the original personnel folder.",()),
    (29,359,"29973d47-f311-5da2-966c-f78ec894d3ef",M,I,"Paul H. Hutchings, Paul Hutchings and Hutchins; WWII and civilian career",
     "No dated employment or branch record reviewed resolves the H. initial and exact surname. Hutchins is not substituted for Hutchings.",
     "Identify a full middle name and wartime posting before linking any directory or service record.",()),
    (32,359,"2ef3740c-bf66-5961-a06d-6a27af44b732",U,R,"J. B. Hutchins; initials-only and wartime search",
     "The two printed initials do not establish an expanded name or connection to another Hutchins. Initial-only discovery is not a work history.",
     "Read a signed name and dated staff or unit entry before assigning the identity.",()),
    (33,359,"f54346ce-da13-5dfa-84ee-3774afe1c145",Q,I,"George A. Hutchinson Jr.; Army comparison, Cornell alumni entry and earlier occupation",
     "The Army field did not match the surviving bulk file. Cornell's alumni obituary identifies a same-name junior architect, but does not link an identifying field or make his Cornell appointment pre-OSS.",
     "Check the wartime OSS filing for birth year, branch and dates before attaching the Cornell record.",("army","cornell")),
    (35,359,"8d927d55-5d5d-50e7-8a46-de0b0f5c1002",M,I,"William E. Hutchinson Jr.; wartime unit and employment",
     "The common surname and suffix have no corroborating field in the index. Similar names with different middle initials and dates are not assigned.",
     "Establish the full middle name and one independently dated role before choosing an employer.",()),
    (36,360,"aa0f5bcf-6acc-596c-b9d7-2273df27bd88",M,I,"Mary A. Hutchison and Hutchinson; wartime work and civil listings",
     "No dated work record independently establishes this Mary A. Name spelling and the next row's Mary E. are kept separate.",
     "Obtain her original signature and wartime division before searching under a fuller or earlier name.",()),
    (37,360,"30cf69c5-78c7-55a0-9a9f-48a06dc23fc9",M,I,"Mary E. Hutchison and Hutchinson; wartime civilian employment",
     "The similar Mary A. filing is neither an identity bridge nor evidence of work. Exact-name discovery did not locate a corroborated period appointment.",
     "Use full middle name, wartime location and department from Box 360.",()),
    (39,360,"ce6630b0-7817-5641-9531-40a95dbaa4d4",Q,I,"T/Sgt. Robert L. Hutson; seven-digit Army match and earlier employer",
     "A July 15, 1941 Army entry matches the padded field and name and reads staff sergeant. The higher printed grade might reflect progression but is not a dated promotion or independent identity bridge.",
     "Use an original dated unit or promotion to confirm the identity before interpreting the older civilian category.",("army",)),
    (40,360,"4c939b02-6da0-5df5-89fc-62e619156e59",M,I,"First Lieutenant Charles G. Hutter, Hutter Jr. or Sr.; wartime roles",
     "Later inventor or aviation records are not tied to the officer's protected field. No grade or earlier industrial role is borrowed from a namesake.",
     "Recover an original branch or unit, signed suffix and duty date before approaching the later sources.",()),
    (41,360,"49aa3f27-5325-5976-8dce-7219298d35eb",M,I,"Fred L. Hutton and Frederick L. Hutton; wartime roster and earlier work",
     "The abbreviated name produces no documented employer or verified Francis/Frederick expansion. A name match without unit or date is not accepted.",
     "Find the full given name and a branch or payroll setting in the original papers.",()),
    (42,360,"370048c3-f0f2-5217-af4d-12f520700b7f",M,I,"Leonard Hutton; 1940–45 employment and military records",
     "The uninitialed filing is not established as a particular Leonard Hutton by same-name wartime or biographical results.",
     "Locate full name and wartime division before matching a directory or service unit.",()),
    (43,360,"95fd74d1-8861-52cf-8242-26e8ef133d07",Q,I,"Robert Leroy Hutton, Robert LeRoy Hutton; Cornell yearbook and wartime context",
     "Cornell's 1904 yearbook gives the distinctive name in an Arts program, but the index supplies no age or second identifier. Education is not an employer, and this yearbook entry remains a lead.",
     "Verify the birth cohort and original name in Box 360 before using the early Cornell record.",("hutton",)),
    (46,360,"b29fbee4-c6f3-5cff-96fe-12255e0f7228",U,R,"Anne R. Huxley, Ann Huxley; wartime occupation and archival records",
     "Other Huxley biographies lack the initial and a signed link to the personnel record. No family relationship or occupation is inferred.",
     "Find a signed fuller name and wartime staff assignment before comparing earlier records.",()),
)


def build():
    index, army, _, _ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 358–360",
                    locator="Printed p. 222, 29 closing first reviews"),
               dict(army,key=P+"army",access_date=DATE,
                    locator="ASNEF.FIN.DAT; targeted padded seven-digit comparison and exact eight-digit lookups")]
    materials = (
        ("1940","https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1940-part-29.htm",
         "Polk's Providence city directory, 1940","R. L. Polk & Co.","Polk city directory, transcribed by LDS Genealogy","1940",
         "Part 29, alphabetical business listing, Boit, Dalton & Church; Nolen L. Hussey is named representative.",C),
        ("1942","https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1942-part-139.htm",
         "Polk's Providence city directory, 1942","R. L. Polk & Co.","Polk city directory, transcribed by LDS Genealogy","1942",
         "Part 139, alphabetical individuals section, Hussey; names the same employer and title.",C),
        ("rhode","https://riveterangravesflags.ri.gov/media/1971/download?language=en",
         "Rhode Island veteran graves registry: Providence","State of Rhode Island","Rhode Island Veterans Grave Flag Program",None,
         "PV003, Swan Point Cemetery, Nolen Hussey row; service context only, no wartime employer or transfer date.",A),
        ("register","https://archive.org/details/officialregiste1944unit_0",
         "Official Register of the United States, 1944","U.S. Civil Service Commission","Government Printing Office / Internet Archive",
         "1944","War Production Board personnel table, Henry F. Hurley, administrative officer; comparison lead only.",A),
        ("philip","https://digitalcollections.hoover.org/internal/media/dispatcher/320783/full#page=2",
         "OSS memorandum on Far Eastern assignments, September 6, 1943","Office of Strategic Services","Hoover Institution Library & Archives",
         "1943-09-06","Roster paragraph, Philip S. Huston (communications); nearby service dates belong to other entries.",A),
        ("housen","https://memorialparchousen.lu/verwundete/","Memorial Parc Housen casualty and prisoner index","Memorial Parc Housen",
         "Memorial Parc Housen",None,"Table under Huse; no suffix or linkage to the OSS index.",C),
        ("husted","https://nysl.nysed.gov/msscfa/sc23259","James William Husted papers, ca. 1853–1943","New York State Library",
         "New York State Library",None,"SC23259, correspondence and military material; a familial name appears, not a separate OSS identity.",B),
        ("hustedloc","https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf",
         "New York World-Telegram and the Sun: biographical file finding aid","Library of Congress",
         "Library of Congress, Prints and Photographs Division",None,"Cross-reference under Semler; Husted includes Jr., not an employer finding.",A),
        ("cornell","https://ecommons.cornell.edu/bitstream/1813/27914/1/078_02.pdf",
         "Cornell Alumni News, September 1975","Cornell University","Cornell University Library",
         "1975-09","Necrology, George A. Hutchinson Jr.; postwar occupational lead pending identity linkage.",B),
        ("hutton","https://www.leofrank.org/library/cornellian/cornellian-1904.pdf",
         "The Cornellian, 1904","Cornell University yearbook staff","The Cornellian; scan hosted by Leo Frank archive",
         "1904","Robert LeRoy Hutton, Arts entry; name lead only, not evidence of pre-OSS employment.",C),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,
                           research_status=status,manual_review_required=True,next_action=action,
                           archival_review_priority="medium" if pid==HUSSEY or status==T else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T03:35:00-05:00",completed_at=DATE+"T03:40:00-05:00",
                             query_text=f"Printed p. 222/{row}: {query}.",query_variant_type="page222_individual_case_review",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    org = organization(P+"boit","Boit, Dalton & Church","insurance agency","finance_and_banking",
                       normalization_notes="Historical name as printed in the Providence directory; no legal continuity or later name is inferred.")
    timing = ("The 1940 firm entry predates OSS's creation. The 1942 directory still lists the same role, "
              "but directory dates do not establish continuous tenure, ending date, or an immediate transfer.")
    aff = dict(key=P+"insurance",person_id=HUSSEY,organization_key=org["key"],
               organization_name_as_found="Boit, Dalton & Church",role_title="Insurance representative",
               relationship_type="employment",employer_name_status="named",start_date="1940",end_date="1940",
               date_precision="Documented 1940 observation; also listed in the 1942 edition; tenure endpoints unknown",
               city="Providence",state_or_region="Rhode Island",country="United States",
               pre_oss_temporal_basis="documented_prewar",identity_confidence=H,claim_confidence="high",
               source_quality=C,publication_status="published",research_notes=timing)
    claim = dict(key=P+"insurance-claim",person_id=HUSSEY,affiliation_key=aff["key"],
                 claim_type="other_pre_oss_affiliation",
                 claim_text="Providence city directories identify Nolen L. Hussey as an insurance representative for Boit, Dalton & Church.",
                 evidence_paraphrase="The 1940 corporate entry names Hussey as representative; the 1942 alphabetical name entry states the same role and agency.",
                 identity_match_assessment=HUSSEY_ID,temporal_assessment=timing,match_notes=HUSSEY_ID,
                 source_quality=C,claim_confidence="high",publication_status="published",
                 sources=[dict(source_key=P+k,support_type="supports" if k in {"1940","1942"} else "context_only")
                          for k in ("index","1940","1942","rhode")])
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 222 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts,organizations=[org],affiliations=[aff],claims=[claim])


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
