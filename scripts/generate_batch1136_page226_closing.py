"""Save individual reviews for the 32 remaining entries on page 226."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

DATE = "2026-11-30"
P = "b1136-p226-closing-"
OUTPUT = ROOT / "research/evidence-page226-closing_batch-1136_2026-11-30.json"
C = "C_reputable_contemporary_or_scholarly"
U, M, Q, H = "unresolved", "ambiguous", "probable", "high_confidence"
I, R, T, O = "needs_identity_review", "requires_archival_review", "needs_temporal_review", "occupation_only_found"
IVERSON = "c060694b-54be-5cac-bf19-0b62b78d020e"
IVERSON_ID = (
    "The OSS index and the contemporary Army report reproduced in Among the Firsts agree on Bernard N. Iverson "
    "and the Technician Fifth Grade rank. The report explicitly places him with OSS and supplies a protected field "
    "that returns one entry with matching name elements in the pinned NARA Army bulk file."
)
IVERSON_TIMING = (
    "The civilian category was recorded at Army entry on December 9, 1942, before his documented 1945 OSS service. "
    "His actual OSS start date is not established. The code supplies no farm name, location of the work, or employment interval."
)

# Row, box, permanent person ID, identity, review status, queries, outcome, next step, checked sources.
ROWS = (
    (2,365,"1e70f506-315a-5dc8-a9ae-2a5c551ea5bb",M,I,"M. Larry Israel / M Larry Israel; indexed Israel entries, wartime service, earlier work",
     "The unnumbered Larry entry cannot be linked to either of the two differently numbered and dated Army matches for Moe L and Morris Israel. "
     "The shared surname and possible name expansion do not establish an alias or employer.",
     "Compare the three signed filing covers, middle name and intake dates.",("army",)),
    (5,365,"b7bdfd1a-61e0-5fd5-bcbf-5bcc0026eec0",U,R,"Phyllis Gail Israel and Phyllis Israel; wartime work and institutional sources",
     "Indexed and partial-name discoveries did not identify the exact three-part name in a contemporaneous school or employment record.",
     "Locate a signed full name and a dated office, locality or work history.",()),
    (7,365,"ea9c4c87-b1c9-5a6b-943e-19e4c8540a61",U,R,"Kresthondis A Ithomitis, Ithomitis; Navy and wartime occupation; optional Army field check",
     "No padded comparison hit in the surviving Army file. The printed name is preserved; no alternate spelling, service branch or employer was verified.",
     "Check the original name spelling and type of the seven-character field before matching a branch register.",("army",)),
    (8,365,"4e7e1b72-6c9c-58e4-b96f-eaec39b8b0ba",M,I,"Jack Ito and Koji Jack Ito; wartime MIS, OSS and earlier occupation",
     "Koji Jack Ito's obituary records wartime Military Intelligence Service, not an OSS appointment. It does not establish that he is the unnumbered Jack Ito filing. "
     "The obituary's named later employer cannot be treated as pre-OSS.",
     "Request a signed Japanese or expanded given name, wartime assignment and a source linking that assignment to the file.",("ito",)),
    (10,365,"555afa50-bc4b-5768-a67f-1fc907bbefb3",M,I,"George Ivankovic / Ivankovich versus George Ivanco; wartime military and occupation",
     "The unnumbered Ivankovic row is not linked to the separate Ivanco Army result. Alternative spellings and later namesakes do not establish an identity or job.",
     "Compare the original file covers and signed surname variants; do not transfer the occupation from the Ivanco row.",("army",)),
    (11,365,"73b45446-bb55-5b01-a83b-5b0f58817d0e",M,I,"Jere J Ivers and Jere Ivers; wartime rosters, occupation and optional padded Army field",
     "The padded Army comparison returned no hit, and the accessible leads did not match the exact initial and a dated role.",
     "Confirm whether the protected field represents an Army or other service identifier and recover his full signature.",("army",)),
    (12,365,IVERSON,H,O,"Bernard N Iverson / Bernard Norman Iverson, Technician Fifth Grade; OSS roster, original report reproduced in memoir, and Army civilian code",
     IVERSON_ID+" "+IVERSON_TIMING,
     "Seek the intake or personnel-file employment statement for a named farm and exact OSS entry date.",("bolland","army","codes")),
    (13,365,"872624c9-496e-552f-8843-e51761c40f91",M,I,"Bud D Iverson / Bud Iverson; wartime Army comparison and civilian occupation",
     "His exact protected field was absent from the pinned Army file. Accessible short-name occurrences do not independently identify the dated wartime filing.",
     "Check the unexpanded given name, branch and field transcription in the original record.",("army",)),
    (14,365,"3d9a37fb-dae2-5d64-bab5-6a0b00eddb15",M,I,"David N Iverson and David Iverson, wartime Navy, Army and aviation",
     "No reviewed roster and dated workplace independently matches the initial and protected field; the six-character field was not assumed to be an enlisted Army serial.",
     "Read the original field label and full middle name before matching an officer or aircraft roster.",()),
    (15,365,"e280ee29-d0ec-5094-947e-35df00f6c14c",U,R,"Fleeta Iverson; wartime occupation, college and archival checks",
     "The exact given name could not be tied to an inspected period employer or an independent bridge to the indexed record.",
     "Find a signed full name, locality and dated work or schooling.",()),
    (16,365,"5325506d-abcf-5155-83b4-671a00d5fe45",M,I,"Chauncey B Ives and Chauncey Bradley Ives; wartime and institutional sources",
     "The published nineteenth-century sculptor record is outside the period. The search does not distinguish a twentieth-century namesake tied to this index.",
     "Obtain full middle name, birth year and contemporary branch or civilian occupation before matching a namesake.",("ives",)),
    (17,365,"50ce10f4-c986-54c7-bba6-aa6b36c354e5",M,I,"Lawrence W Ives and Lawrence Ives; exact field and wartime directory comparisons",
     "The exact field has no hit in the pinned Army file. Shorter-name wartime results do not supply both the W. initial and linked documentation of a pre-OSS employer.",
     "Confirm the field and branch on the file, and then consult a relevant dated unit or civil directory.",("army",)),
    (18,365,"a8cfa55d-5f72-5e8f-8506-3e88fb67ce25",U,R,"Virginia L Ivie and Virginia Ivie; wartime federal and civilian work",
     "No inspected discovery gives a date and the exact initial tied to the filing. Similar Ivy names are not substituted.",
     "Identify her signed full name and historical work location or employing office.",()),
    (19,365,"8dda490b-9b8a-5da3-aa98-a945f96da13e",M,I,"Michel M Ivy / Michel Ivy; exact Army comparison and civilian employment",
     "The protected field is shared with another index record and returns no surviving Army hit. Michael and other Ivy forms do not verify the printed Michel spelling.",
     "Check both source files, their signatures, and the correct protected field before attributing any civilian occupation.",("army",)),
    (22,365,"dc215a10-c8c1-5a0a-bbc2-6fe265d9896c",M,I,"Konichi Iwami and Koichi Iwami; wartime official and historical employer checks",
     "The modern same-surname executive is not evidence about the wartime filing, and no reviewed period source validates the alternative romanization.",
     "Find the signed form or original Japanese characters and a dated earlier role.",()),
    (23,365,"9a8b3430-8a84-5a87-9c33-e0eeb2fc2b74",Q,I,"Chikara D Iwamoto / Chikara Iwamoto; Poston roster lead and National Archives personnel finding aids",
     "A Poston transcription matches the full name and initial but does not bridge the OSS filing or say where he worked. "
     "The Army intelligence index hits for Iwao and Ryoji Iwamoto are different given names.",
     "Locate a primary Poston record plus an OSS intake or cross-reference tying the person and work dates together.",("poston","irr")),
    (24,365,"80ebfd04-239b-5a21-95cd-8ab4611fbdbe",Q,T,"Yoshiaki Iwamuro / Iwamuro Yoshiaki; Heart Mountain literary magazine, period work and OSS timing",
     "The archive's exhibit credits Iwamuro Yoshiaki with wartime literary editing. It does not establish that the activity was paid or when it fell relative to OSS. "
     "A 1953 newspaper's bank role is postwar and excluded.",
     "Find the original OSS date and use copies of the magazine to distinguish an earlier editorial affiliation from paid work.",("heart","nikkei","iwamuro1953")),
    (25,365,"4e2f1253-a07a-5d39-b1d5-29be14bb13dc",M,I,"John S Iwanowski / John Iwanowski; Army, Polish service and prewar occupation",
     "The accessible surname and shorter-name finds do not tie the S. initial to an exact individual, date or employer.",
     "Obtain the original middle name, branch or nationality notation without assuming nationality from the surname.",()),
    (26,365,"79da2aae-ce71-5c47-9d95-6f98d462e367",H,T,"Frank Iwase, period newspaper reports, wartime Bancroft notes and pre-OSS work",
     "The 1948 Pacific Citizen identifies Frank Iwase by the exact name and explicitly reports his wartime OSS service. "
     "The unnamed textile work was reported in 1948, not before OSS; an earlier same-name mention is not an employer. "
     "The 1945 local community assignment lacks an independent bridge and clear ordering.",
     "Request the OSS entry date and pre-hire education and employment statement; compare the contemporary regional records against the signed form.",("iwase1948","iwase1945","iwase1943")),
    (28,365,"9e198463-67f5-5442-9afc-bb8430937b05",U,R,"Stanley S Iwucz and Stanley Iwucz; wartime rosters and padded Army field",
     "The optional Army comparison found no hit, and discovery results did not corroborate the exact spelling and a prior workplace.",
     "Check the signature, field type and dated service or employment history.",("army",)),
    (32,366,"96ea1adc-bed6-5165-a067-f349662bbcf7",Q,I,"Marianne D Jachens and Marianne Dieter; wartime employment and Leonia/Dartmouth context",
     "Later reports support a Marianne Dieter Jachens namesake, but neither ties her to OSS nor identifies her earlier work. "
     "A spouse's educational and military history is not evidence for her.",
     "Verify whether D. represents Dieter in the signed OSS file and check her own dated education and work.",("jachens","dartmouth")),
    (34,366,"02678bc3-4124-5f53-bc43-9112be59cd6f",M,I,"Anne H Jackson and Anne Jackson; wartime federal, aviation and civilian work",
     "Historic occurrences do not distinguish the indexed Anne H Jackson from other Anne Jacksons or establish a pre-OSS employer.",
     "Find her signed middle name and two period identifiers, such as recruiting office and locality.",()),
    (35,366,"bfa1e0d5-70c8-5bbd-bc27-f156a3c8d0b2",M,I,"Benjamin L Jackson Jr / Benjamin Jackson Jr; military rosters and WWII occupation",
     "The initial and junior suffix are not both corroborated by an independent dated service or work record tied to OSS.",
     "Check the full middle name, suffix and signed branch or office; do not substitute for a senior namesake.",()),
    (36,366,"24a451f8-8e72-5840-a23a-f188126f7ea8",Q,I,"Boyd Jesse Jackson and Boyd Jackson, Marine Corps casualty record and contemporary military news",
     "The military press and casualty-card lead identify a Marine under the complete name. Neither bridges that record to the OSS index or identifies a pre-OSS assignment or employer.",
     "Compare the signed file and any protected military identifier with the original Marine record before assigning a role.",("boyd",)),
    (37,366,"b2c3ac57-6c1b-5bff-b209-888d8697afe1",M,I,"Charles Regin Jackson / Charles Reginald Jackson; novelist and C. D. Jackson alternatives",
     "The clipped Regin does not establish the full middle name. The novelist Charles Reginald and Time executive Charles Douglas are distinct. "
     "Neither research collection establishes that the indexed record belongs to its subject.",
     "Use the original full signature and appointment documentation before adopting a middle name or the Time connection.",("cd","novelist")),
    (40,366,"c55c1bdc-3eee-58a5-a621-5746ea248001",M,I,"Eleanor M Jackson / Eleanor Jackson, wartime OSS, OWI and occupation",
     "Period directory and partial-name discoveries do not match the exact initial and independent anchoring evidence needed to transfer an occupation.",
     "Establish the signed middle name, locality and wartime office before matching employer records.",()),
    (41,366,"c50aab80-6c06-5b7e-ae2b-61e9b2ed1890",M,I,
     "Ellen B Jackson / Ellen Jackson; wartime government, archived directories and employment",
     "No dated role has both the correct middle initial and an independent link to the indexed filing.",
     "Find her full middle name and a period office or recruitment record.",()),
    (42,366,"6c85d3d0-8a52-5163-9284-ec01be82f15f",M,I,"Ethel A Jackson / Ethel Jackson; wartime occupation and civil directories",
     "Civil and institutional namesakes are not independently joined to the printed middle initial, an OSS role, and an earlier employer.",
     "Recover signed or maiden name variants and dated work or locality from the file.",()),
    (43,366,"f7bed660-d657-548f-a3df-bb2d9eb22253",M,I,"Gene K Jackson and Gene Jackson; archival WWII personnel and prewar work",
     "Readily discoverable shorter-name results do not establish the K. initial and the indexed identity. Gene is not expanded to Eugene without evidence.",
     "Verify the full signed given and middle names, then check branch or institutional records.",()),
    (44,366,"b99b49b3-e233-5cc7-aeb4-f644dfe553e7",M,I,"George Jackson; exact-name WWII OSS and official-source searches",
     "The unnumbered, no-initial entry and common full name are insufficient to distinguish multiple wartime and later namesakes; none is assigned.",
     "Require at least two additional corroborating details from the original file before assigning an occupation.",()),
    (45,366,"0f2b1552-b174-5e85-ac27-2b0cfb8cf27e",U,R,"Guernsey Jackson and reverse name-order variants; WWII archival and occupational queries",
     "Geographic Guernsey results and later exact-name leads do not independently link the unusual given name to this wartime filing or a dated role.",
     "Check the original signed given name and the section or recruiting office before searching an employer.",()),
    (46,366,"3208fc94-23be-5ead-a194-a95751405248",M,I,"Herbert E Jackson and Herbert Jackson; wartime military, OSS and occupation",
     "The military-roster leads lack independent confirmation of exact middle initial and connection to the OSS record.",
     "Find his signed full name and dated unit or workplace; distinguish other Herbert Jackson entries.",()),
)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 365–366",
             locator="Printed p. 226, case-specific row and box"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; protected-field comparison; December 9, 1942 entry for Bernard N. Iverson"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 172, printed p. XIII, category 3-16"),
    ]
    material = (
        ("bolland","https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/",
         "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland's Unconventional War","Gerhard L. Bolland",
         "Casemate Publishers","2022-05-12","Print p. 176, reproduction of W. E. Colby's report to Skabo, April 30, 1945; identifying field omitted",C),
        ("ito","https://obits.staradvertiser.com/2021/06/27/koji-jack-ito-27062021/","Koji “Jack” Ito obituary","Family-placed notice",
         "Honolulu Star-Advertiser","2021-06-27","Obituary body; separate MIS service and postwar civilian work",C),
        ("ives","https://www.metmuseum.org/art/collection/search/11236","Isaac Newton Phelps, sculpture by Chauncey Bradley Ives",
         "The Metropolitan Museum of Art",
         "The Metropolitan Museum of Art",None,"Artist attribution and nineteenth-century dates; namesake check only",B),
        ("poston","https://azgw.org/lapaz/wwiiposton03.html","WWII Poston I–J: name transcription",None,
         "La Paz County AZGenWeb",None,"Iwamoto entry; discovery only, not proof of identity or employment","E_discovery_only"),
        ("irr","https://www.archives.gov/iwg/declassified-records/rg-319-army-staff/personal-name-files-new.html",
         "IRR Personal Name Files","National Archives and Records Administration","National Archives",None,
         "Surname Iwamoto; the given names shown are not Chikara",A),
        ("heart","https://exhibits.heartmountain.org/bungei/works-by-heart-mountain-tanka-association/",
         "Works by Heart Mountain Tanka Association","Heart Mountain Wyoming Foundation","Heart Mountain Wyoming Foundation",None,
         "Digital Bungei exhibit, Iwamuro Yoshiaki entry",B),
        ("nikkei","https://discovernikkei.org/en/journal/article/3987/","Research on Japanese American Literary Magazines: Heart Mountain",
         None,"Discover Nikkei / Japanese American National Museum",None,"Founding and editing of Heart Mountain Bungei; OSS dates not covered",B),
        ("iwamuro1953","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.037_%2321_Nov_20_1953.pdf#page=4",
         "Pacific Citizen, November 20, 1953","Pacific Citizen","Pacific Citizen","1953-11-20","Personnel reference to Yoshiaki Iwamuro; post-OSS",C),
        ("iwase1948","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.027_%2309_Aug_28_1948.pdf#page=3",
         "Nisei Ex-OSS Man Goes to Japan on Business Trip","Pacific Citizen","Pacific Citizen","1948-08-28",
         "Physical p. 3; names Frank Iwase and reports his earlier OSS service",C),
        ("iwase1945","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.021_%2307_Aug_18_1945.pdf#page=6",
         "Pacific Citizen, August 18, 1945","Pacific Citizen","Pacific Citizen","1945-08-18","Printed p. 6, Homecoming Welcome arrangements",C),
        ("iwase1943","https://digicoll.lib.berkeley.edu/record/172699/files/cubanc6714_b268r26_0020.pdf#page=87",
         "Wartime field notes, name reference to Frank Iwase",None,"The Bancroft Library, University of California, Berkeley",
         None,"Digital object 172699, physical p. 87; name only, no employment evidence",B),
        ("jachens","https://www.mossfeaster.com/obituaries/richard-dick-c-jachens-41119/obituary",
         "Richard C. Jachens obituary",None,"Moss Feaster Funeral Home","2010-09","Names Marianne Dieter Jachens; no pre-OSS job for her",C),
        ("dartmouth","https://archive.dartmouthalumnimagazine.com/article/1962/2/1/1941",
         "Class of 1941 notes, February 1962","Dartmouth Alumni Magazine","Dartmouth Alumni Magazine","1962-02",
         "Marianne and Dick Jachens reference; later context only",B),
        ("boyd","https://media-cdn.dvidshub.net/pubs/pdf_62909.pdf","Military newspaper issue, July 1, 1948",None,
         "Defense Visual Information Distribution Service","1948-07-01","Report names Boyd Jesse Jackson among recovered wartime personnel; no OSS link",A),
        ("cd","https://www.eisenhowerlibrary.gov/research/finding-aids/jackson-c-d","Papers of C. D. Jackson",
         "Dwight D. Eisenhower Presidential Library","Dwight D. Eisenhower Presidential Library",None,
         "Biographical note for Charles Douglas Jackson; not the novelist or proof of the indexed name",B),
        ("novelist","https://teaching.shu.ac.uk/ds/sle/Dionysos%20OCR/Dionysos_Vol%205_No%202_.pdf",
         "Recovering the Author of The Lost Weekend: Notes on Charles Jackson","John W. Crowley",
         "Dionysos; Sheffield Hallam University repository",None,
         "Vol. 5, no. 2, printed p. 3 identifies the novelist Charles Reginald Jackson; no bridge to OSS",C),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in material)
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,
                           archival_review_priority="medium" if status in {T,O} else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T04:47:00-05:00",completed_at=DATE+"T04:51:00-05:00",
                             query_text=f"Printed p. 226/{row}: {query}.",query_variant_type="page226_individual_case_review",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    key=P+"farmhand"
    affiliation = dict(key=key,person_id=IVERSON,occupation="General farm hand",role_title="General farm hand",
                       relationship_type="unknown",start_date="1942-12-09",
                       date_precision="Army entry observation only; not the start of employment",
                       pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=H,
                       claim_confidence="medium",source_quality=A,publication_status="publish_qualified",
                       research_notes=IVERSON_TIMING)
    claim = dict(key=key+"-claim",person_id=IVERSON,affiliation_key=key,claim_type="occupation",
                 claim_text="Bernard N. Iverson's December 1942 Army enlistment record lists him in the civilian category for general farm hands.",
                 evidence_paraphrase="The official December 9 entry carries civilian code 316; the period codebook identifies general farm hands.",
                 identity_match_assessment=IVERSON_ID,match_notes=IVERSON_ID,temporal_assessment=IVERSON_TIMING,
                 claim_confidence="medium",source_quality=A,publication_status="publish_qualified",
                 sources=[dict(source_key=P+"army"),dict(source_key=P+"codes"),
                          dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 226/12, Box 365"),
                          dict(source_key=P+"bolland",support_type="context_only")])
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 226 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts,affiliations=[affiliation],claims=[claim])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
