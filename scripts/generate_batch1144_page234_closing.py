"""Save the remaining case-specific page 234 outcomes and held sources."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1144-p234-closing-"
OUT = ROOT / "research/evidence-page234-closing_batch-1144_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
ROWS = (
    (1,377,"f3626c35-48eb-5376-8a04-ce0123a5933c",I,"Owen Johnson, Owen McMahon Johnson and Owen D Johnson; archival literary and wartime official-name checks",
     "The Beinecke finding aid documents novelist Owen McMahon Johnson’s career, but the unnumbered OSS row has no corroborating identifiers. A First Lieutenant Owen D. Johnson is listed separately. Neither biography nor grade transfers to this record.",
     "Verify the signed middle name, agency, dates and recruiting locality against the original filing.",("yale",)),
    (4,378,"2e922cb0-d905-5416-a280-18a594973c00",I,"Priscilla L Johnson and Priscilla Johnson, wartime civil employment and period press",
     "Shorter-name historical and newspaper discovery does not join the L. name to a dated wartime appointment or earlier employer.",
     "Find the signed full name and dated intake office or previous workplace.",()),
    (6,378,"fb321724-ccda-5fb4-92d7-65b4b7a77be6",I,"Rachel Johnson, R Johnson; federal staffing, period newspapers and Army-field layout",
     "The printed field is not in the ordinary numeric comparison. The one-name and wartime directory results do not link an exact signed name and job to the filing. No military affiliation is assumed.",
     "Read the original field label and signature and require dated agency, recruiting or employment evidence.",("army",)),
    (7,378,"a84ef076-913a-51af-ac6c-a8cca775416c",I,"Raymond R Johnson and Raymond Johnson; period rosters, wartime service and earlier-work discovery",
     "Shorter-name military leads and local newspaper results do not prove the R. expansion or OSS linkage. No prior assignment is assigned.",
     "Confirm the signed name and independently dated place and branch or employer before selecting a match.",()),
    (8,378,"b48fefea-3a0c-5e56-8ec9-0ad281c05e32",I,"Reynold C Johnson; exact Army field, 1940, 1944 and 1945 San Francisco directories, automotive industry and wartime records",
     "No exact Army field hit. The 1944 and 1945 directories list an exact-name Reynold C. Johnson with Transport Motor Co.; the checked 1940 entry establishes the firm's presence but not this person's role. The wartime listings do not connect the protected field to the file, date OSS entry, or establish the nature of his business relationship. Later self-named dealership material is not backdated.",
     "Check the Box 378 cover and intake date, then locate an independently dated San Francisco employment or business document identifying the same person.",
     ("army","polk40","polk44","polk45")),
    (11,378,"1babdbb5-efbe-5a21-b262-75b59f9d7667",I,"Robert L Johnson and Robert Johnson; 509th Parachute Infantry archival transcription and WWII prior-duty records",
     "A namesake has dated Army entry and 509th Infantry service. This index row has no field or grade that could corroborate the match and no documentary link to that unit was found.",
     "Find the signed middle name, official field or enlistment locality and dated recruiting context before using the infantry records.",("509rl",)),
    (12,378,"c70b39ea-31fb-5c63-8f4a-0b2747a1a76a",I,"Robert G Johnson and Robert Johnson; Air Forces and other period rosters; occupation records",
     "Same-surname Air Forces and service results do not share a verified G. name and a dated connection to this filing. No prior job is assigned.",
     "Obtain the signed full middle name and two independent wartime observations such as branch and location.",()),
    (18,378,"f9efc687-b20f-55d8-9204-7882b4c8301e",I,"Ronald A Johnson and Ronald Johnson, WWII military discovery, archival and earlier-work records",
     "Multiple service and abbreviated-name records do not identify the indexed Ronald A. Johnson or establish an earlier employer. No officer rank is inferred.",
     "Verify signed middle name and dated recruiting agency or locality before comparing any military roster.",()),
    (19,378,"220da6d5-e608-58fb-94b2-8a34ca124988",I,"Roy R Johnson and Roy Johnson; exact Army field, wartime memorial and prewar employment discovery",
     "No exact Army field hit. Same-name veteran and directory discoveries do not corroborate the field and full R. name together.",
     "Read the exact field label and signed middle name, then confirm earlier dated duty or civilian work in an independent document.",("army",)),
    (20,378,"983ea859-72ca-5a68-ba8c-dc153a1b64d1",I,"Ruby I Johnson, Ruby Johnson and Ruby Irene Johnson as a search variant; prior CIA and LoC attempts, wartime namesake and employment searches",
     "The preliminary official-source searches yielded no joined appointment. Later same-name notices and genealogy do not supply a verified I. expansion or dated workplace. The unrelated Ruby Johnson records must remain separate.",
     "Read the signed middle name, agency and wartime appointment date in Box 378 before checking a linked prewar directory.",()),
    (21,378,"a7e35cda-dd61-511d-8f1e-a664802a29cf",I,"Russell C Johnson and Russell Johnson; wartime military and civilian research, compare possible middle names",
     "The Vietnam memorial is later service for a namesake, and older regional or genealogy leads do not link a C. name to this wartime filing. No middle name is adopted.",
     "Verify the full signed name and independently dated recruiting locality or prior organization.",()),
    (22,378,"4add4eed-ef9b-51f6-a78a-a79d890e7d30",I,"Lieutenant Colonel Stewart C Johnson, Lt Col Stewart Johnson and Stewart Carl Johnson; WWII general orders and optional restored-prefix test",
     "No name-qualified candidate in the optional restored-prefix check. The Carl expansion and wartime roster discovery do not verify the printed grade, original field and filing together.",
     "Obtain a signed middle name and independent commissioning or promotion order, then trace the earlier appointment.",("army",)),
    (24,378,"6219d9d7-b3ce-5a95-8526-6c5d1ec65b3d",I,"Captain Trois E Johnson, Trois Johnson, and Troy or Trios as search-only forms; Army and Allied wartime records",
     "The index prints Trois. The optional restored-prefix check found no name-qualified comparison, and the variant or shorter-name captain results do not establish this filing. No spelling or branch is inferred.",
     "Check the signature and field type, then compare a separately sourced dated commission and prior workplace.",("army",)),
    (25,379,"0f352be4-2bab-5107-a0c5-2f64e6eec9b0",I,"Vernon A Johnson, Vernon Alton Johnson and Vernon Johnson; wartime veterans memorial and Bataan biography",
     "The Bataan account names a 1937 Civilian Conservation Corps affiliation for a Vernon Alton Johnson and places his return to the United States in October 1945. No bridge to the printed prefixed field or OSS filing was found. Neither work nor wartime assignment transfers.",
     "Compare the original RA field and signed middle name to a separately dated service record; establish whether the folder is wartime OSS or later.",("bataan","va-vernon")),
    (27,379,"ea596f62-ed50-5683-9989-0566f37a7a6a",I,"Virginia L Johnson and Virginia Johnson; wartime civilian, period local and military discovery",
     "Neither shorter-name institutional documents nor same-initial memorial leads verify a signed L. name and period appointment for this entry.",
     "Find the signed middle name and recruitment locality or dated federal agency record before attributing an occupation.",()),
    (28,379,"96399d2d-65bf-542d-9354-bfc1b8d15ba6",I,"Walter C Johnson and Walter Johnson; optional padded Army comparison and official WWII memorial or workplace discovery",
     "No optional padded Army field hit. The veteran memorial provides a same-name candidate but no joined printed field or wartime recruiting chain.",
     "Check the original field type, full signed middle name and dated posting or civilian employment statement.",("army","va-walter")),
    (31,379,"567f73f7-c572-5a7b-ad5d-9cf0bed460fe",I,"William R Johnson and William Johnson; period letters, official-service and earlier-employer discovery",
     "The R. name is not expanded in the index. Wartime archive and shorter-name leads do not corroborate the full identity or a date-bounded workplace.",
     "Obtain a signed middle name, recruiting locality and dated unit or employer before choosing a candidate.",()),
    (34,379,"eb186c7d-3b64-5326-b70c-f90015bd8666",I,"Willie W Johnson, Willie Johnson and William W Johnson as a search-only variant; military and period employment discovery",
     "Willie is not silently expanded. Several similarly named personnel are separately indexed; the records discovered do not join the W. name, a dated branch and this signature.",
     "Read the signed given and middle names and verify a dated independent posting or workplace.",()),
    (35,379,"1d2723e9-903c-54f2-ba8b-eb798604adec",I,"Second Lieutenant Albert S Johnston Jr, Albert S Johnston and Albert Sidney Johnston; suffix, period commissions and optional padded comparison",
     "No optional padded Army hit. Wartime lists and a same-name memorial do not establish the printed officer field and original signature. The historical general's name is not transferred.",
     "Verify the signed full name, suffix and dating of the Second Lieutenant commission and then trace a prior role.",("army",)),
    (36,379,"079cf092-7bca-5173-b2f8-efae8e87de5b",R,"Carlotta Johnston, Charlotte Johnston and Carlotta Johnson as search-only variants; historical directories and WWII civic records",
     "Modern council results are outside the period; older variant and genealogy discoveries do not link an indexed Carlotta Johnston to a wartime job. No spelling correction is made.",
     "Find the signed name and wartime locality or hiring office, then compare dated occupation material.",()),
    (37,379,"cddd09c2-7eb6-590c-9327-e7d17ced0d8c",I,"Catheryn U Johnston, Catherine U Johnston and Katheryn Johnston; optional restored-prefix Army and federal staff records",
     "The printed Catheryn and U. remain as indexed. The optional Army check found no name-qualified candidate, and newspaper and shorter-name discovery do not establish an alternate spelling or earlier role.",
     "Verify the signed given and middle names, field type and dated war agency or service record.",("army",)),
    (38,379,"b8a8a7a4-79f3-5b01-8e55-370446c37ade",I,"Staff Sergeant David Johnston, S/Sgt David Johnston; U.S. and Allied veteran listings and field-layout check",
     "The nine-digit printed field is outside the ordinary exact comparison. U.S. and Canadian same-name military sources lack a verified bridge to this grade and field. No branch or occupation is assigned.",
     "Read the original field length and branch, then verify a dated staff sergeant posting and civilian history.",("army",)),
    (39,379,"a1f1b602-6774-5ac8-9e99-dbf6ac4c28fd",I,"Eileen L Johnston and Eileen Johnston; wartime civilian and institutional archives, prior occupation discovery",
     "Shorter-name historical and occupational leads do not independently corroborate the L. expansion and a dated appointment. No employer is identified from the surname alone.",
     "Confirm the signed full name and recruiting locality or file date before searching period employers.",()),
    (40,379,"d753f432-4dc8-5d24-affb-9a0254b9d8c4",I,"Frederick B Johnston, Fred B Johnston and Frederick B Johnson explicitly separate; optional restored-prefix Army check",
     "The optional Army check did not produce a name-qualified result. The previous page's Frederick B. Johnson and the pilot's different surname do not support an identity bridge for Johnston.",
     "Verify the signed surname and middle name and original field label against dated service or work documents.",("army",)),
    (43,379,"27bc05ad-7380-5030-bf75-e481fd382606",I,"Haold A Johnston, Haold Johnston and Harold A Johnston; exact Army, official and period press discovery",
     "No exact Army comparison hit. The printed Haold is preserved. Harold results do not link the middle initial and field or establish a signed correction.",
     "Read the signature and original field, and corroborate a dated independent appointment or employer before changing any normalized name.",("army",)),
    (44,379,"1f89ac98-67e5-57f6-8d17-9b4d820b5d3a",I,"James R Johnston, James Johnston and James Robert Johnston; WWII military, historical local and earlier-work discovery",
     "A possible middle-name expansion and broader same-name leads do not identify this filing or an earlier role. No expansion is adopted.",
     "Find the signed full middle name and a dated locality, branch or prior-work form that ties to this filing.",()),
    (45,379,"64a06f8b-ab11-5269-898f-d1cb79b4ae27",R,"Katehryn Johnston, Kathryn Johnston and Katherine Johnston as search-only forms; wartime institutional and federal records",
     "The printed Katehryn is preserved. Alternate spellings retrieve other people; none independently documents the signed name or a dated wartime appointment.",
     "Check the signature, dates and recruitment office before connecting any spelling variant to a workplace.",()),
    (46,379,"d1a0134d-a87d-5859-80de-360b84641705",I,"Marion M Johnston and Marion Johnston; wartime roster, civilian employment and namesake discovery",
     "The military and archive results do not connect the M. name to a signed filing and dated earlier work. No sex, military branch or institution is inferred.",
     "Establish signed middle name and recruitment locality or branch in the personnel file, then compare dated earlier records.",()),
)


def build():
    idx,army,_,_=official()
    sources=[
        dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 377–379",
             locator="Printed p. 234; individual source row and box in each case"),
        dict(army,key=P+"army",access_date=DATE,
             locator="Pinned ASNEF.FIN.DAT; exact, optional padded and optional restored-prefix comparisons"),
    ]
    refs=(
        ("yale","https://ead-pdfs-new.library.yale.edu/1404.pdf","Guide to the Owen Johnson Papers",None,
         "Beinecke Rare Book and Manuscript Library, Yale University",None,
         "Biographical note, physical p. 4: Owen McMahon Johnson; WWII OSS filing not stated",B),
        ("polk40","https://ldsgenealogy.com/CA/books/Polks-Crocker-Langley-San-Francisco-city-directory-1940-part-595.htm",
         "Polk’s Crocker-Langley San Francisco city directory, 1940","R. L. Polk & Co.",
         "R. L. Polk & Co. via LDS Genealogy","1940","Transport Motor Company section; the business is listed, not the personnel linkage",C),
        ("polk44","https://ldsgenealogy.com/CA/books/Polks-Crocker-Langley-San-Francisco-city-directory-1944-part-600.htm",
         "Polk’s Crocker-Langley San Francisco city directory, 1944","R. L. Polk & Co.",
         "R. L. Polk & Co. via LDS Genealogy","1944","Transport Motor Company listing; exact name in parentheses, timing and identity bridge held",C),
        ("polk45","https://library.sfgenealogy.org/directory/san-francisco-county-directory/1945/1945_908.pdf",
         "Polk’s Crocker-Langley San Francisco city directory, 1945","R. L. Polk & Co.",
         "R. L. Polk & Co. via SFgenealogy","1945","Johnson alphabetical listing, digital leaf 908; exact name and company without appointment date",C),
        ("509rl","https://www.509thgeronimo.org/soldierjohnsonrl/soldierjohnsonrl.html","Robert L. Johnson",None,
         "509th Parachute Infantry Association site",None,"February 1942 Army entry and unit order transcriptions; namesake only",C),
        ("bataan","https://bataanproject.com/johnson-pvt-vernon-a/","Johnson, Pvt. Vernon A.",None,"Bataan Project",None,
         "Opening biographical paragraphs and October 1945 return chronology; namesake only",C),
        ("va-vernon","https://www.vlm.cem.va.gov/VERNONAJOHNSON/80843F0","Vernon A Johnson’s memorial page",None,
         "Department of Veterans Affairs, Veterans Legacy Memorial",None,"WWII service memorial; namesake discovery only",A),
        ("va-walter","https://www.vlm.cem.va.gov/WALTERCJOHNSON/8CFF407","Walter C Johnson’s memorial page",None,
         "Department of Veterans Affairs, Veterans Legacy Memorial",None,"Service memorial; namesake discovery only",A),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in refs)
    people,attempts=[],[]
    for row,box,pid,status,query,note,step,evidence in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status="unresolved" if status==R else "ambiguous",
                           identity_evidence=note,research_status=status,next_action=action,
                           manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=14 if row==20 else 1,started_at=DATE+"T07:11:55-05:00",completed_at=DATE+"T07:21:00-05:00",
                             query_text=f"Printed p. 234/{row}: {query}.",query_variant_type="individual_case_review",
                             outcome="source_reviewed" if evidence else "no_result",sources_reviewed=1+len(evidence),
                             research_notes=note+(" Consulted: "+", ".join(P+k for k in evidence)+"." if evidence else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 234 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
