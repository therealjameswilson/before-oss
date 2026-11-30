"""Record the remaining individual first-review outcomes for printed page 232."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1142-p232-closing-"
OUTPUT = ROOT / "research/evidence-page232-closing_batch-1142_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# Keep the individual search clues, reasons, and next steps together.
ROWS = (
    (1,374,"a94efbce-6b98-5d94-bb4f-d41ef738c97f",I,"Edward J John, Edward John, and Johns as a search-only variant; Army exact and period records",
     "No exact Army field hit. The nearby Johns surname is not substituted; shorter-name directories and veteran leads do not corroborate the J. middle name and official field.",
     "Read the signed surname and original field, then test a dated regional work or military record.",("army",)),
    (2,374,"86f6b76b-ec0c-58d5-b2cf-2a642e916978",I,"Frank B John and Frank John; official wartime intelligence and local-directory discovery",
     "Broad archive and directory leads do not contain a verified bridge from Frank B. John to the file; named Frank Johns candidates cannot be substituted.",
     "Determine the signed middle name and the recruiting office or prior work locality.",()),
    (3,374,"dbfc6957-abe4-5f44-8548-67e4dc6ef594",R,"Sophronia G John, Sophronia John and possible St John/Johnston search variants; federal employment and period names",
     "The results with St John, Johnson and Johnston use other name elements or lack a wartime filing link. A distinctive given name is not enough to change the surname or identify a workplace.",
     "Read the signed surname, middle name and hiring or recruiting locality; do not adopt a guessed variant.",()),
    (5,374,"48565fc3-47e9-54c0-b450-80fdb7a9e234",I,"Fred W Johns and Fred Johns; exact Army comparison and wartime Navy or Army records",
     "No exact Army field hit. Military and memorial candidates do not corroborate the W. expansion and protected field together.",
     "Check the field type and signed middle name; verify branch before interpreting later military references.",("army",)),
    (6,374,"0b07954a-b894-5cbc-8277-8f73b653e5b0",I,"Harry E Johns, Harry Johns, Pfc and Private First Class; OSS and period rosters",
     "The printed Pfc is a useful discriminator, but reviewed discovery does not supply a joined dated roster for Harry E. Johns and the OSS filing. The grade does not itself identify a unit or pre-OSS occupation.",
     "Compare signed middle name, Army or Marine branch, and a dated posting or prior-work statement.",()),
    (9,374,"86c5d1fd-182a-5991-89f8-6c7934193d86",I,"Philip L Johns, Philip Johns and Phillip Johns; wartime military, civil and local news discovery",
     "Neither alternate spelling nor shorter-name wartime results establish the L. name and a dated affiliation. No grade or field is printed here.",
     "Use a signed middle name and contemporary locality or unit to distinguish namesakes.",()),
    (10,374,"fab31da3-4a42-5de6-9ef7-7ba85ea2eaeb",I,"Vernon L Johns, Vernon Johns and Vern Johns; official intelligence and wartime records",
     "The abbreviation Vern is a search aid only. Similar-name public biographies and general wartime references do not prove a middle initial, service or earlier employer for this entry.",
     "Obtain full signed given and middle names and a dated institution or military posting.",()),
    (11,375,"4e4521f0-8f21-5cee-9132-800f9a02082f",R,"A. R. Johnson, A R Johnson and Johnson A R; official wartime and historical roster discovery",
     "The index only supplies A. and R. Different expansions have many namesakes and none establishes this identity. It is not assumed to be the separate Arthur R. Johnson.",
     "Find the signed given and middle names plus a recruiting office before grouping or assigning an occupation.",()),
    (13,375,"80faabfb-fe69-5582-801b-248cbe93a3d8",I,"Albin Johnson, Albin Johanson and Albin Johansson; Swedish-language and Allied wartime records",
     "Swedish spellings and the diplomatic literature identify potential comparators, not a connection to this uninitialed index line. Born-in-Sweden and wartime intelligence are not inferred.",
     "Verify original signed spelling, nationality if documented, and unit or recruiting office before widening the search.",()),
    (15,375,"0352aac7-1db3-5c0b-8a37-3a18002d532c",I,"Arnold F Johnson and Arnold Johnson; exact Army comparison and wartime service discovery",
     "No exact Army field hit. Regional veteran and military-history leads do not verify both the F. name and protected field.",
     "Check whether the field belongs to a different agency or branch, then locate a dated earlier assignment.",("army",)),
    (16,375,"c767cf15-ddbe-5e7c-908a-b0c67723b2f1",I,"Arthur R Johnson and Arthur Johnson; wartime intelligence history, census discovery and military namesakes",
     "The census and broader intelligence results do not identify a middle name and verified OSS appointment for this row. No link to A. R. Johnson is assumed.",
     "Obtain the signed middle name and intake locality or duty; compare the initials-only folder independently.",()),
    (17,375,"a9c4eb78-ab61-5f4d-bda9-3d0298f667cb",I,"Barbara J Johnson and Barbara Johnson; period government personnel, civilian work and wartime rosters",
     "A modern same-name obituary describes a person born in 1940 and cannot support OSS-era employment. Other results fail to verify the J. name and a wartime role; Barbara E. remains separate.",
     "Seek a signed middle name and dated appointing office, then an independently linked employer.",()),
    (18,375,"af125f9b-5d8b-58bc-8ad1-f21ef23d1f5d",I,"Barbara E Johnson and Barbara Johnson; 1940s civilian office and historical newspaper discovery",
     "Same-name memorial and household discoveries do not identify the E. name, a wartime office, or a prior employer. No name or work transfers from Barbara J. Johnson.",
     "Check the signed middle name and recruiting office, then seek a period civil-service document.",()),
    (19,375,"922aeed8-8d4e-5cfe-99b9-38d6b9923fb9",I,"Bernard S Johnson and Bernard Johnson; WWII Army, later service and employment discovery",
     "The printed field starts with letters and was not in the exact all-numeric Army comparison. Same-name service leads do not prove that field, a branch or a wartime appointment.",
     "Read the label and full form of the original field as well as signed middle name and dated service.",()),
    (20,375,"e834ac63-463c-5da5-ac07-9daab5a278c5",I,"Betty E Johnson, Betty Johnson and Elizabeth E Johnson as a search variant; wartime civil roles and directories",
     "There is no verified Elizabeth expansion. General directory and obituary leads do not independently join the E. initial and recruitment period.",
     "Verify the signed given and middle names and a relevant wartime locality or institution.",()),
    (23,375,"cf4543da-dad0-5e33-b48a-eadc072daea6",I,"Catherine J Johnson and Katherine J Johnson; WWII civilian service and archival discovery",
     "Same-name veteran and memorial leads do not connect to the index; the similar Katherine form is not a documented variant.",
     "Check the signed given name, middle name and wartime appointment before attributing any institution.",()),
    (25,375,"30d6dbbb-d0c7-5ae9-a7a7-9ea11c903259",I,"Christine F Johnson and Christine Johnson; federal work, ward or roster mentions and local archives",
     "Federal and local archival searches did not locate a dated appointment for the F. name; membership in the general pool of people with this surname is not evidence.",
     "Find the signed middle name, location and intake agency to anchor a prior-work search.",()),
    (26,375,"1190b5c1-e2b6-5d8a-b430-2a4fb858e0ce",I,"Clayton E Johnson Jr, Clayton E Johnson and Clayton Johnson; wartime service, suffix and occupational discovery",
     "The nearby Charles R. Johnson Jr. has a different name and field. Broader Clayton names or an omitted Junior suffix do not independently connect the index line to a wartime role.",
     "Compare the signed suffix and full middle name with a dated wartime appointment and locality.",()),
    (27,375,"b0c7cddc-43ae-512b-9388-88246617a4f1",I,"Clifford G Johnson and Clifford Johnson; optional padded Army comparison plus service roster discovery",
     "No optional padded Army hit. A 35th Division listing under a shorter name cannot corroborate the G. name and printed field. No infantry or other assignment is inferred.",
     "Check the printed field's type and original length and find an independent wartime roster for the signed name.",("army",)),
    (28,375,"46c5d573-d63f-5b44-ab34-6d2bef76120a",I,"Clifford L Johnson and Clifford Johnson; exact Army comparison and military or occupational namesakes",
     "No exact Army field hit. A same-middle-initial genealogy discovery does not establish a dated connection to this entry. No record is merged with Clifford G. Johnson.",
     "Recover a signed middle name and official field; verify the enlistment date or recruitment locality separately.",("army",)),
    (30,375,"f735b78e-4374-5180-9c76-0b189d024737",I,"Donald A Johnson and Donald Johnson; exact OSS searches, intelligence, broadcasting and military records",
     "Historical broadcasting and service discoveries do not jointly corroborate the A. name and an OSS appointment. Postwar broadcasting appearances cannot be backdated.",
     "Compare the signed middle name with a dated wartime agency or assignment, then an earlier work statement.",()),
    (31,375,"5501aa15-e170-5836-a0fe-959fa0c23e31",R,"Edd Johnson, Ed Johnson and Edward Johnson; official and historical discovery",
     "The index prints Edd. Shortened or expanded alternatives bring many unrelated names. The adjacent Eddie W. Johnson is not used to fill this record.",
     "Verify the indexed spelling against a signed record and obtain a dated recruiting locality or staff position.",()),
    (32,375,"98993038-4365-5dcd-84c0-1e937bad6b2a",I,"Eddie W Johnson, Eddie Johnson and W. expansion; optional padded Army comparison and period records",
     "No optional padded Army hit. A later same-initial name born in 1938 cannot support an OSS-time occupation. The separate Edd Johnson entry lacks a bridge.",
     "Read the original field and signed names, then seek a dated occupational or service document.",("army",)),
    (34,375,"a2f34820-5215-5853-b0c4-07a4e0f209ab",I,"Private First Class Edward R Johnson; exact Army comparison, war-service interviews and military records",
     "No exact Army field hit. Grade and name alone are insufficient to identify a particular service branch, wartime posting, or occupation; Edward W. is separate.",
     "Read the signed middle name and original field; require an independently dated posting with the listed grade.",("army",)),
    (36,375,"a10350e8-390f-57c7-99ae-8fa356672370",I,"Eleanore L Johnson, Eleanor L Johnson and Eleanore Johnson; wartime civil employment and local history",
     "The index has the final e. Archival, scholarly and newspaper discoveries with shorter or later name variants do not establish a dated affiliation or prove a spelling correction.",
     "Verify the signed first and middle names and a dated wartime locality or employer.",()),
    (37,375,"93dbdb19-e543-5be2-9cc9-68d70f609f78",I,"Electa S Johnson and Electa Johnson; wartime civil work and the Mystic Seaport manuscript collection",
     "The seaport finding aid documents a prominent sailing namesake, not a link to the S. initial or this filing. Her wartime roles cannot be transferred to the indexed person.",
     "Find a signed full name and at least one dated recruiting detail before comparing relevant manuscripts.",("mystic",)),
    (38,376,"d74e2cd0-3d55-5559-b75f-ad51525c1b96",I,"Eli R Johnson and Eli Johnson; optional padded Army comparison, historical directories and first-name variants",
     "No optional padded Army hit. Mixed directory and records discovery did not verify the printed initial or protected field.",
     "Read the original field type and full signed middle name and use a dated locality or branch as corroboration.",("army",)),
    (41,376,"2bdde252-a419-5c69-b825-5eb1a0ca4b0f",I,"Lieutenant Elmer G Johnson; official veterans register and original wartime service searches",
     "The VA memorial lists an exact-name WWII Army staff sergeant, not the printed lieutenant grade. A rank change is possible but not established, and no record links that veteran to this filing.",
     "Get the signed full name and a commission or promotion order before accepting a namesake.",("va",)),
    (42,376,"d39dced1-83f4-570e-be4f-d641d61e1b25",I,"Ernest E Johnson and Ernest Johnson; WWII Army and civil records",
     "The six-character field is outside the ordinary exact comparison. No qualified restored WAAC lead was found in the bounded rerun. The generic service and public archive hits do not link a full name to this filing.",
     "Identify the original field's agency and signed middle name, then seek independent dated military or employer evidence.",("army",)),
    (44,375,"00393281-7038-537c-bbb9-8c0707cee901",I,"Eules Johnson and Eules M Johnson; both index entries, regional directories and WWII searches",
     "The adjacent Box 376 Eules M. Johnson has a full nonshared Army field and a dated labor-category observation. This Box 375 entry has neither; no proof of duplication or earlier work was found.",
     "Compare both signed folders and look for a direct cross-reference or matching protected field before merging.",()),
)


def build():
    index,army,_,_=official()
    sources=[
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 374–376",
             locator="Printed p. 232, individual row and box"),
        dict(army,key=P+"army",access_date=DATE,
             locator="Pinned ASNEF.FIN.DAT; exact no-hit and separately labeled restored-prefix and padded comparisons"),
        dict(source(P+"va","https://www.vlm.cem.va.gov/ELMERGJOHNSON/A021939",
                    "Elmer G Johnson's memorial page",None,"Department of Veterans Affairs, Veterans Legacy Memorial",None,
                    "Service panel: World War II Army staff sergeant; no evidence tying the memorial to OSS",A),access_date=DATE),
        dict(source(P+"mystic","https://research.mysticseaport.org/coll/coll240/",
                    "Irving and Electa Johnson Collection",None,"Mystic Seaport Museum, Collections & Research",None,
                    "Collection 240; historical note and collection description, namesake discovery only",B),access_date=DATE),
    ]
    people,attempts=[],[]
    for row,box,pid,status,query,note,step,refs in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status="unresolved" if status==R else "ambiguous",
                           identity_evidence=note,research_status=status,next_action=action,
                           manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T06:37:45-05:00",completed_at=DATE+"T06:44:00-05:00",
                             query_text=f"Printed p. 232/{row}, Box {box}: {query}.",query_variant_type="individual_case_review",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 232 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
