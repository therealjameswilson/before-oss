"""Record the final 28 first-review outcomes for printed page 236."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1146-p236-close-"
OUT = ROOT / "research/evidence-page236-closing_batch-1146_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# Individual reviews of the indexed row, Army comparison, and targeted records.
# These are documented outcomes, not negative employment findings or completed
# original-file examinations. Printed grades and names stay immutable.
ROWS = (
    (1,381,"f20c767d-02e7-5355-9da6-b975023eca7d",I,"Huber J Jones, Hubert J Jones as a search-only spelling; protected RA field, Army and period service discovery",
     "The sole pinned Army result with the printed given name and J. initial does not agree with the printed field. A comparison-only numeric rendering of the RA entry yielded no hit. The search spelling Hubert is unverified and gives no basis to assign a branch or prior work.",
     "Read the original field with its label, the signed first and middle names and the date of service before linking the Army namesake.",()),
    (2,381,"b80fbe7e-3720-59e5-b17b-98f38046577c",I,"Second Lieutenant Jack C Jones, Jack Jones; padded field, Army and Navy officer registers, and wartime flight rosters",
     "The optional padded comparison does not match; eight Army entries share Jack Jones with C. The 1945 Army register lists a Jack J. Jones, the Navy register lists Jack Jessie Jones, and a flight roster's Jack C. is Timken. None proves a service branch or predecessor for this filing.",
     "Read the original grade, commissioning authority and field with signed name; seek a roster that carries the same identifiers.",("army-register","navy-jack","303rd")),
    (3,381,"7d63871f-960e-5917-8f28-5417327a29c7",I,"James C Jones and James Jones; wartime OSS, military rosters and 1940–1942 employment discovery",
     "The unnumbered and ungraded line cannot be linked to one of 139 Army entries sharing the first name and C. initial. The military and earlier workplace searches supply no separate service or locality marker for this OSS filing. No namesake or adjacent James E. or James H. Jones history is used.",
     "Obtain the signed C. name and two additional identifiers, such as a recruiting locality and dated unit or employer.",()),
    (4,381,"9f5c2b03-6515-51b0-80a6-3a3ade762517",I,"James E Jones and James Jones; WWII veteran and prewar workplace queries and comparison with the James C. and H. filings",
     "The Army comparison has 254 entries sharing the E. initial and first name. Wartime honor and burial records provide name-only leads, not a field or workplace for this unnumbered row. Nothing joins it to the separately numbered James H. Jones or his late Army observation.",
     "Verify the signed middle name and recruiting locality, then find a dated employer or military appointment for that person.",()),
    (6,381,"b93eb8a8-e184-5d9b-93f8-c3ffb0fe603a",R,"Jean S Jones, Jean Jones; wartime clerical employment, period directories and women's service discovery",
     "The Army file has no matching given name and S. initial. The unnumbered index and the search results for abbreviated or later Jean Jones names do not establish a period workplace or appointment. No military or civilian classification is inferred from the name.",
     "Find the signed S. expansion and hiring locality or agency before comparing period staff and service records.",()),
    (8,381,"f0b7ab9c-ce7e-50c7-9e64-54f3f6d79aad",R,"John U Jones, John V Jones as a separate lookup only; Army names and wartime government and city-directory discovery",
     "The PDF prints U. A John U. name does not match the Army comparison. Variant-name news and directory material give no corroborating identifier; the indexed U. is not changed to V. No prior organization is established.",
     "Inspect the signed middle name and dated recruiting locality or employer on the original file, then search both only if warranted.",()),
    (9,381,"2dbc471a-df4a-5c85-ad57-c83b5b6199ad",I,"John J Jones, John Jacob Jones Jr.; exact Army field, 1945 officer list, and 458th Bombardment Group wartime crew and casualty record",
     "The printed field had no exact Army bulk hit. The 458th roster gives the pilot John Jacob Jones Jr. a different protected field; the officer-register John J. checked likewise does not match the indexed field. There are 91 matching first-name and J.-initial Army entries. No aircraft assignment is transferred.",
     "Verify the original protected field and signed suffix or middle name, then require a separate period identifier before considering the pilot.",("458th","army-register")),
    (12,381,"339079c0-bd76-503a-956b-6c8faa100e56",I,"Joseph C Jones, Joseph Jones; regional wartime veteran records, early employment and Army initials",
     "The unnumbered line cannot select one of 35 Joseph Jones Army entries with C. The wartime names without the middle initial and the regional namesake findings do not give an independent bridge to this filing. This is not the indexed Corporal Joseph P. Jones.",
     "Read the C. expansion and enlistment or recruitment locality from the filed documents, and corroborate both against earlier work.",()),
    (17,382,"70da553c-8f7d-50c4-af13-e7146f3c5dac",I,"Lieutenant Leonard T Jones, Leonard Jones; Army and Navy register text and wartime service leads",
     "There are two Army entries consistent with the printed name and T. initial, but no field on the OSS line to tie either to the lieutenant grade. The checked 1945 officer-register text does not establish that identity. Neither the branch nor the dated sequence is inferred from Lt.",
     "Check the signed T. expansion, nationality and dated commission or branch, independently of Leonard F. Jones.",("army-register","navy-register")),
    (19,382,"beb34d44-5ab1-5e6f-9c0b-2dfe51e48c32",I,"Lombard C Jones, Lombard Jones; book illustration, the 1940 Smithsonian account and federal wartime publication discovery",
     "No Army result uses the distinctive given name with C. The Smithsonian account's 1940 donation is under a Mrs. entry and does not document his work. Postwar travel-guide illustration leads and the OWI finding aid do not establish pre-OSS employment or an OSS link. No inferred illustrator or government employment is assigned.",
     "Find the signed full name and a dated illustration credit, publisher contract, or direct government staffing record linked to Box 382.",("smithsonian","owi")),
    (20,382,"f98a7e6d-3b96-524d-b638-3a7dc8112f9e",I,"Louis A Jones, Louis Jones and Lewis Jones as search-only alternatives; wartime Army and occupation discovery",
     "Seven Army entries share Louis Jones with A. The index supplies neither grade nor field; nearby wartime and later namesake leads do not verify the A. identity or a dated workplace. Louis is retained as printed, not corrected to Lewis.",
     "Read the signed first and middle names and recorded locality before selecting a service record or prior employer.",()),
    (22,382,"e6ae0ecb-85a3-514c-86d6-918b560292bb",R,"Lucelle P Jones, Lucelle Jones and Lucille P Jones as a search-only spelling; wartime clerical, directory and institutional leads",
     "The pinned Army comparison has no matching Lucelle P. entry. Searches with Lucille and without the middle initial are name-only leads; no source independently connects the spelling, P. and a pre-OSS workplace. The original Lucelle spelling is retained.",
     "Find the signature and P. expansion, recruiting locality, and dated personnel declaration before treating a spelling variant as this person.",()),
    (24,382,"7231b32e-6c0c-5fea-b199-db9a1dfb1b2e",R,"Newton J Jones and Newton Jones; 1940s workplace, regional newspapers and Army name variants",
     "No Army entry matches the J. initial. Shorter-name results and regional references do not establish the middle name or a dated role for the unnumbered index entry. No military or industry history is assigned.",
     "Check the original signed middle name and appointment or residence locality before examining the corresponding period employer sources.",()),
    (25,382,"3d4355fe-30a9-5fd9-92b7-f05ca6e89ddf",I,"Parks W Jones, Parks Jones and Park Jones as discovery variants; exact Army field, officer registers and Georgia newspaper catalog",
     "The eight-digit field has no exact Army hit and no Army result has the printed first name plus W. The Georgia library catalogs a 1954 clipping for Parks Jones, but its catalog description has no middle name, indexed field or date of earlier work. The namesake is not adopted.",
     "Verify the full W. name and original field type; compare the cited regional lead only if Box 382 gives an independent geographic link.",("parks","army-register")),
    (26,382,"190e56e4-f37b-5764-a235-47218d32ea27",I,"Philip P Jones, Philip Jones and Phillip Jones as a separate spelling; wartime Army field, officer register and prewar professional discovery",
     "The field has no exact bulk hit and the printed Philip and P. combination is missing in the Army comparison. The variant spelling and other middle initials are not corroborated; no attorney, officer grade, or employer is assigned.",
     "Confirm the signed first and middle names and the original protected field before comparing dated professional or commission records.",("army-register","navy-register")),
    (27,382,"0d11cf7c-99ba-5aa0-ade8-7f6ca3ef5b00",I,"Ralph C Jones, Ralph Jones; short protected field, literal also AS note, Army and Navy officer registers and wartime unit leads",
     "The optional numeric expansion yielded no Army match. Twenty-four Army name hits share the C. initial. The checked Army and Navy officer text does not establish a link to the short field and C. The filing's literal also AS note does not establish a branch, grade or second posting.",
     "Read the file's field label and what the original cross-note refers to; require a full signature and dated posting or prior employer.",("army-register","navy-register")),
    (28,382,"c0d60fc6-fe78-5567-8bee-a6029f698888",I,"Richard A Jones and Richard Jones; seven-digit padded lead, 1945 Army officer register, Navy register and period service searches",
     "The optional padded field produced no bulk hit; 43 Army entries share the name with A. A Richard A. in the officer register has a different field after formatting comparison. That commission and the shorter-name workplace leads are not assigned.",
     "Inspect the original field type and signed middle name, then verify an independent dated service or work record.",("army-register","navy-register")),
    (29,382,"844b108a-59f2-561a-ac98-557809f0f790",I,"Richard G Jones and Richard Jones; Army initials, early workplace discovery and Ithaca directory OCR lead",
     "Seventeen Army entries share the given name and G. initial. The checked school directory result describes Robert G. Jones and Richard G. Kent, not Richard G. Jones, and is postwar in any event. There is no employer or military identity link to the unnumbered OSS row.",
     "Verify the signed G. name, hiring locality and employment dates before using any related directory or service record.",("ithaca",)),
    (30,382,"fb35f45c-52ee-5b1e-9be5-18c0f6192742",I,"Robert F Jones and Robert Jones; short field, military register and oil-employment and obituary discovery",
     "Neither optional numeric padding nor the checked officer-register text establishes an F. match with the short field. There are 87 matching F.-initial Army name entries. The nearby names and broad oil-sector queries do not connect a named company to this filing.",
     "Find the signed F. name and the original field label, then require two independent clues to select a dated work or service record.",("army-register","navy-register")),
    (31,382,"e9f98fd7-3cdc-5f33-8e4c-9196b470fe72",I,"Robert W Jones and Robert Jones; short field, Army and Navy register, and WWII military memorial cross-check",
     "The optional numeric padding did not hit. The Army file has 153 W.-initial names. Calverton transcribes more than one Robert W. Jones across distinct service eras and the Navy register's Robert Leonard Jones has a different middle name. No one is joined to this short index field.",
     "Read what type of field is printed and obtain the signed W. expansion and period locality before using a military or workplace record.",("army-register","navy-robert","calverton")),
    (32,382,"750ba789-28f6-588d-8126-69610095f5f0",I,"Robert O Jones and Robert Jones; Army comparison and Calverton Army veteran transcription",
     "The burial transcription names a WWII veteran Robert O. Jones with an Army grade. Twenty-six names with O. appear in the Army file. The OSS filing supplies no field, grade or locality to select that veteran. Neither his grade nor an employer is assigned.",
     "Find the signed O. expansion, dated service or employment record and independent locality in the original file.",("calverton",)),
    (33,382,"8082be74-587b-5890-a3ba-2c574e8b22c1",I,"Robert H Jones and Robert Jones; wartime service, company and civilian occupation discovery, and other indexed H.-initial filings",
     "The Army comparison has 111 H.-initial names. No protected field is printed on this row, and the candidate notices do not identify it. The earlier page 234 Robert H. Johnson record has a different surname; the adjacent Robert E. staff sergeant has a different initial and filing.",
     "Require the signed H. expansion and a dated workplace or posting with two corroborating identifiers before assigning an earlier role.",()),
    (35,382,"78c6c325-27d7-53ae-a6c5-cd7c80234c5f",I,"Robert Jones, R Jones; wartime pilot histories, no-initial Army search and comparison across neighbouring Robert filings",
     "The Army comparison contains 2,110 Robert Jones records before distinguishing middle initials. A National WWII Museum interview describes a Michigan pilot and earlier farm work, but the uninitialed index has no field, locality or grade binding that history. Adjacent initialed cases remain separate.",
     "Read the signed full name and seek at least two independent identifiers before attaching any prewar work, school, or military service.",("wwii-museum",)),
    (38,382,"31358b09-c426-527d-a19e-b9707ecd1793",I,"Roy F Jones, Roy Jones; short field, wartime aviation and officer-register sources",
     "Optional zero-padding did not yield a bulk hit; there are 11 Army entries with the printed F. name. The 1945 Army officer text names Roy M. Jones, and the checked Navy and contemporary aviation leads do not tie an F. name to the short index field. No branch, flight duty or civilian work is assigned.",
     "Verify the protected field type, signed middle name and earliest dated service or civilian workplace record.",("army-register","navy-register")),
    (40,383,"f9dd2653-989f-59b7-9152-78b3b9ff8349",I,"Smith P Jones, Smith Jones and P Smith Jones as discovery variants; Army identifier and wartime record discovery",
     "Neither the exact Army field nor the printed given name and P. initial hits. Searches with reversed name elements return people with other filed names and do not justify a reversal or branch assignment.",
     "Compare the signed name order and field label on the form, then seek a dated second record that links that name to a posting or employer.",("army-register",)),
    (42,383,"eae2762f-4f9f-5c64-877c-26e24343c995",I,"William E Jones and William Jones; WWII manuscript and operations sources, earlier employment, and Army name frequency",
     "The Army comparison gives 230 name and E.-initial hits. A veterans manuscript discovery with the same printed initials does not distinguish this unnumbered filing; its item could not be verified here. No wartime itinerary, employer, or work dates are assigned.",
     "Verify the signed E. expansion, locality and service or hiring dates before comparing the veterans archive namesake.",()),
    (43,383,"dd9917dd-11e5-5591-8a6d-d71f9e9fea33",I,"William T Jones, William Thomas Jones and William Jones; WWII U.S. and Allied records and period teaching or government employment",
     "There are 111 T.-initial Army entries. The full-name teaching and Allied memorial discoveries lack a verified link to Box 383; the index supplies neither grade nor field. No academic employer or foreign posting is assigned.",
     "Use the signed T. expansion and dated nationality, locality and appointment from the original file to distinguish the names.",()),
    (44,383,"e2d47194-d411-598e-bac7-825fd844b858",I,"William W Jones and William Jones; wartime unit and employment search, Army name comparison and separate Johnson spelling",
     "There are 89 W.-initial Army name matches. This unnumbered Box 383 row does not share the surname of the earlier numbered William W. Johnson entry. Airborne and other same-initial leads do not attach to this row. No earlier civilian or military history is assigned.",
     "Read the W. expansion and a dated branch or workplace from Box 383; do not borrow identifiers from the Johnson filing.",()),
)

SOURCES = (
    ("army-register","https://archive.org/details/officialarmyregi1945unit","Official Army Register for 1945","U.S. War Department",
     "U.S. Government Printing Office; Internet Archive","1945-01-01","Bounded text search of the alphabetical Jones entries; names checked separately from protected fields",A),
    ("navy-register","https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USN-USMC-1945.pdf","Register of Commissioned and Warrant Officers of the United States Navy and Marine Corps","Bureau of Naval Personnel",
     "U.S. Government Printing Office; HyperWar","1945-07-01","NAV PERS 15,018; bounded text search and selected name checks, not a coverage claim",A),
    ("navy-jack","https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USN-USMC-1945.pdf#page=425","Register of Commissioned and Warrant Officers of the United States Navy and Marine Corps","Bureau of Naval Personnel",
     "U.S. Government Printing Office; HyperWar","1945-07-01","NAV PERS 15,018, image 425; given and middle name Jack Jessie, not Jack C.",A),
    ("navy-robert","https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USN-USMC-1945.pdf#page=357","Register of Commissioned and Warrant Officers of the United States Navy and Marine Corps","Bureau of Naval Personnel",
     "U.S. Government Printing Office; HyperWar","1945-07-01","NAV PERS 15,018, image 357; Robert Leonard Jones, not Robert W.",A),
    ("303rd","https://www.303rdbg.com/p-rost-nopqr.html","303rd Bombardment Group crews by pilot: N–R",None,
     "303rd Bomb Group historical roster",None,"Rogan crew, March 12, 1943; Jack C. has surname Timken",C),
    ("458th","https://458bg.com/combat-crews/jonesj/","John Jones Crew — Assigned 753rd Squadron, May 26, 1944",None,
     "458th Bombardment Group (Heavy) historical site",None,"Pilot line and transcribed casualty interrogation naming John Jacob Jones Jr.; indexed field does not agree",C),
    ("smithsonian","https://transcription.si.edu/pdf/25714/NASM-NASM.2008.0009-M0000025-00110","Lee Ya-Ching Papers: Correspondence, American Bureau for Medical Aid to China, 1940–1943",
     "Lee Ya-Ching papers","Smithsonian National Air and Space Museum Archives","1940-04-09","Flight account, receipts; no named employment for Lombard C. Jones",B),
    ("owi","https://www.archives.gov/files/research/foreign-policy/related-records/rg-208-owi-preliminary-inventory.pdf","Preliminary inventory of the records of the Office of War Information",
     "National Archives and Records Service","National Archives and Records Administration",None,"RG 208; Booklet Division is a series-level lead, not an identified appointment",A),
    ("parks","https://dlg.usg.edu/record/dlg_gco_gco-hk-00019022","Newspaper clipping about Parks Jones published November 23, 1954",None,
     "Calhoun-Gordon County Library Obituary File; Digital Library of Georgia","1954-11-23","Catalog description gco-hk-00019022; uninitialed name, no earlier job in the description",B),
    ("ithaca","https://www.tcpl.org/sites/default/files/content/archive/ICD_1949_Index-start.pdf#page=32","Ithaca Directory, 1949",None,
     "Tompkins County Public Library","1949","PDF image 32, directory school section; the OCR lead names other people",C),
    ("calverton","https://interment.net/data/us/ny/suffolk/calverton/calverton-national-cemetery-records-johnston-jonke.htm","Calverton National Cemetery records: Johnston–Jonke",None,
     "Interment.net transcription of cemetery records",None,"Alphabetical Jones entries; Robert O. and W. leads without a link to the OSS file",C),
    ("wwii-museum","https://www.ww2online.org/view/robert-jones","Jones, Robert",None,
     "The National WWII Museum, Digital Collections",None,"Oral history: Prewar to Pilot Training; not linked to the uninitialed OSS entry",B),
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 381–383",
             locator="Printed p. 236; each attempt records its original row number and box"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; bounded exact-field, name, and explicitly optional comparisons"),
    ]
    sources.extend(dict(source(P+tag,url,title,author,publisher,date,locator,quality),access_date=DATE)
                   for tag,url,title,author,publisher,date,locator,quality in SOURCES)
    people, attempts = [], []
    for row,box,pid,status,query,note,action,refs in ROWS:
        action = f"Review Box {box}. {action}"
        people.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",identity_evidence=note,
                           research_status=status,next_action=action,manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T08:24:30-05:00",completed_at=DATE+"T08:33:00-05:00",
                             query_text=f"Printed p. 236/{row}, Box {box}: {query}.",query_variant_type="individual_case_review",
                             outcome="source_reviewed",sources_reviewed=2+len(refs),
                             research_notes=note+" Consulted: "+", ".join(P+ref for ref in ("index","army",*refs))+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 236 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
