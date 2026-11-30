"""Record the remaining 32 individual page-225 reviews."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1135-p225-closing-"
OUTPUT = ROOT / "research/evidence-page225-closing_batch-1135_2026-11-30.json"
M, U, Q, H = "ambiguous", "unresolved", "probable", "high_confidence"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
BARBARA = "48d1e69c-03d0-587e-9df1-48a0e63b39b3"
BARBARA_ID = (
    "The Salem News obituary identifies Barbara Iselin Sears by her birth surname and explicitly connects her to OSS. "
    "Foxcroft's own roster independently matches that full name and the 1939 class. The index has no protected identifier to check."
)

# Row, box, person, identity, status, actual query families, note, next step, consulted source keys.
ROWS = (
    (1,363,"2ad41d57-635c-5f29-9b0a-b61af1f64ac0",M,I,"Shirley H. Ipsen and Shirley Ipsen, WWII civilian work and archives",
     "Namesake and cemetery discoveries do not corroborate the H. initial, wartime role or a named pre-OSS workplace.",
     "Obtain a signed middle name, dated intake and period locality.",()),
    (2,363,"ed8ff3dd-fc43-511f-91fd-096078acaef2",M,I,"Philip V. Ireland and Philip Ireland, civil occupation and OSS",
     "Other Philip Ireland discoveries lack the printed V. initial and an independent match to this filing. No geographic or literary career is attached.",
     "Compare the original signature and middle name before approaching exact-name career sources.",()),
    (4,364,"cee964ba-1b3a-5c87-ad6b-bbe802922530",M,I,"Technician fifth grade James Irmiter, Army comparison and civilian work",
     "No exact field hit in the surviving Army bulk file. The later Iowa newspaper search lead was a different forename and not a period source.",
     "Verify the protected field, rank and dated predecessor in the original military or personnel record.",("army",)),
    (6,364,"db4a459f-923c-5c3d-8f11-dba54401cf90",U,R,"D.H. Irons, D. H. Irons; initials-only archival and occupational searches",
     "The short printed form has no independently supported expansion or named prior employer.",
     "Find a signed full name or a corroborating wartime section before expanding either initial.",()),
    (7,364,"a257d392-9142-58cf-918e-58bd011b65f5",M,I,"Warren Irvin and Warren Irving; WWII rosters and early work",
     "Neither alternate surname nor a same-name service result supplies two period corroborators. The surrounding Irving rows do not verify a variant.",
     "Check the original signed surname, location and military or civilian assignment.",()),
    (8,364,"e1711727-2496-5b1c-a5b1-3b104decb365",M,I,"George J. Irvine, George Irvine; military, military-adjacent and civilian namesakes",
     "The wartime discovery set includes multiple George Irvines without the J. initial and index link. Nationality and employer are not inferred.",
     "Use a signed full name and documented branch or department to distinguish same-name candidates.",()),
    (9,364,"b1210330-4b70-5768-b2cf-193c3276eefb",U,R,"Lilbourn C. Irvine, Lilbourn Irvine; wartime references and occupation",
     "Rare given-name occurrences in other families do not establish this complete indexed name, earlier work, or a military assignment.",
     "Check the original spelling and signed expansion of C. before attaching a contemporary record.",()),
    (11,364,"65e81ae6-5044-5899-ac89-2b3dc3cabfb3",M,I,"Floyd Irving Jr., Floyd Irving; optional padded comparison and WWII work",
     "The seven-digit comparison found no surviving Army hit. The junior suffix distinguishes the filing but does not tie it to a particular employer.",
     "Recover a dated service or workplace record with the suffix and signed first and middle names.",("army",)),
    (13,364,"ce1bf622-a90d-5db4-89d2-2d4398696742",U,R,"Hoyt G. Irving, Hoyt Irving; wartime service and 1940 occupation",
     "No reviewed discovery gives the exact initial and a period identity bridge or earlier job. Nearby Irving roles are not transferred.",
     "Obtain a signed full name and geographic or official duty context.",()),
    (14,364,"1b1361ac-0426-531a-a7e7-6ffdbc32e269",M,I,"John L. Irving, John Irving; wartime military and employer context",
     "The six-digit field was not converted into an enlisted Army number. Search results do not resolve the common name and L. initial to a single workplace.",
     "Determine the field's type and match an original appointment or prior job using dated corroborators.",()),
    (15,364,"dbe20717-45a7-543d-99f4-df6931fe01c4",U,R,"Marcella Dolor Irving and Marcella D. Irving; prewar civilian appointment",
     "No accessible exact dated employer or signed alternate surname was independently linked. The printed Dolor form is retained.",
     "Read the original full signature and dated unit, office or workplace.",()),
    (17,364,"7731a21c-83b5-5c44-8bbd-8b4540dbb58a",M,I,"Charles A. Irwin and Charles Irwin; shorter field and officer-candidate roster",
     "The padded Army comparison found no hit. Signal Corps roster discoveries do not independently bridge the indexed field and date. The different Irving surname is not substituted.",
     "Match the original service field, middle name and dated assignment before adopting a class roster.",("army",)),
    (18,364,"3a82c19e-044b-51dd-bf97-65a8ec96fd39",U,R,"Captain L.T. Irwin; seven-digit comparison and officer records",
     "The padded lead found no hit; the comparison is not an officer-roster coverage test. No exact expansion, branch or predecessor unit was established.",
     "Find a signed officer appointment, full initials and branch in the original file.",("army",)),
    (19,364,"4933be6f-22ac-5bca-b29e-53f68cacdbaf",M,I,"Richard C. Irwin; Army comparison, wartime roster and civilian occupation",
     "The padded field returned no surviving hit. Later biographical and directory results do not independently tie a dated job to the exact C. initial.",
     "Locate the original service field, full middle name and area to distinguish same-name records.",("army",)),
    (20,364,"9e3de161-062f-599b-a458-f3c29cc7d632",M,I,"George R. Isaac, George Isaac; seven-digit comparison and adjacent filing",
     "No padded comparison hit. George R.W. Isaac has an additional initial but no agreeing protected field or documented cross-reference. Neither career is borrowed.",
     "Compare signed covers before merging or interpreting similar George Isaac results.",("army",)),
    (21,364,"638949cb-ecee-54f9-af63-f04f39515d92",M,I,"George R.W. Isaac, George R. W. Isaac and George R. Isaac; wartime directories",
     "The additional W. is preserved. No documented cross-reference connects it to the separate R. entry and no dated employer was verified.",
     "Find both signed expansions and an independent dated duty or workplace.",()),
    (22,364,"6b2f1837-0302-5cfe-bab9-ed863b8291b7",U,R,"Lester Benjami Isaac / Lester Benjamin Isaac; exact and expanded-name wartime searches",
     "The printed field visibly ends at Benjami. Expanded-name results do not justify correcting it or establish a period employer.",
     "Read the full signed middle name and address the truncated column before matching a workplace.",()),
    (23,364,"4cfa56af-e5bf-56c1-9bea-12a8316fa152",M,I,"Major Ralph W. Isaac; wartime officers and civilian work",
     "The short numeric field is not assumed to be an enlisted serial. The reviewed discoveries fail to link the middle initial, rank and prior role.",
     "Obtain a commission, assignment order or personnel summary with a corroborating field.",()),
    (24,364,"e6b0e052-4531-59fc-afe0-cc25b8fcac7e",M,I,"Corporal Ira L. Isaacs, Ira Isaacs; wartime records and early job",
     "Same-name or surnames-only military discoveries do not link the rank and middle initial to a date and named employer.",
     "Locate an original roster, service number or wartime locality and check occupation separately.",()),
    (25,364,"a350d21c-edc1-591b-a2e7-86001f686d91",M,I,"Eileen Isaacson; prior civilian work and wartime index context",
     "No dated employment and independent identifier corroborate the name-only filing. Irving Isaacson's separately documented career is not attributed.",
     "Obtain a signed name, locality or office before matching a civil directory.",()),
    (29,364,"76b4d57a-238c-5a81-bcc2-ee8594f6b555",Q,T,"Ayus Isarasena, อายุส อิศรเสนา ณ อยุธยา; Free Thai service and earlier career",
     "The Pridi Institute identifies a Free Thai officer under the Thai name and describes a wartime relationship with OSS. "
     "It neither names the indexed person's earlier school or employer nor bridges the separately printed Isavasena surname.",
     "Check the dated liaison/intake records and memorial volume; distinguish pre-OSS affiliation from concurrent Allied work.",("thai",)),
    (31,364,"d572996f-8156-5d63-8ac7-508396602332",M,I,"Ayus Isavasena and Isarasena; compare index variant and Thai wartime sources",
     "The same given name and similar surnames suggest a lead, not a merge. The reviewed Thai history cannot independently explain the v/r difference between printed rows.",
     "Obtain both referenced folders or an original bilingual signature linking the spellings.",("thai",)),
    (32,364,"d51f5d7d-2030-5ed8-8eb3-29fb893a9a6c",U,R,"Lieutenant Fable Isberg and variant surname/given-name queries",
     "The PDF prints Fable. No dated officer result verifies that full spelling and earlier service or occupation.",
     "Identify the original spelling, commission date and branch without normalizing the forename by guesswork.",()),
    (33,364,"de764b29-5558-5798-9840-fb0a3e994a0c",Q,I,"Herbert S. Isbin and Herbert Stanford Isbin; chemical-engineering papers and wartime affiliation",
     "An academic finding-aid discovery under the fuller name could not be directly inspected; later publications cannot establish a pre-OSS job or exact identity on their own.",
     "Request Box 364 or original papers for dates, a signed full name and the relation of education or employment to the index.",()),
    (34,364,"00bc147d-0374-5654-9bf8-d68ad656687f",M,I,"Arthur Iselin Jr.; seven-digit comparison, past banking and wartime officer references",
     "No padded Army hit. Banking directories and historical same-name discoveries lack an independent suffix and service bridge to a particular prior employer.",
     "Verify the signed suffix, field type and 1940–1942 chronology before assigning a bank or firm.",("army",)),
    (35,364,BARBARA,H,T,"Barbara Iselin and Barbara Iselin Sears; Foxcroft class 1939, Sarah Lawrence attendance and OSS",
     BARBARA_ID+" The obituary places the two schools before OSS-associated staff work but establishes neither a precise intake date nor a civilian employer.",
     "Check Sarah Lawrence attendance dates and the personnel file for any separately documented immediate civilian predecessor.",("barbara","foxcroft")),
    (39,365,"96edf8b0-af1d-5595-bfb5-4b3f41c3957f",U,R,"Charlotte Evan Isherwood and Charlotte E. Isherwood; WWII employment",
     "No dated role and independent match were located for the printed Evan middle name. Other Isherwood careers do not supply evidence.",
     "Find a signed full name and dated original office or employer.",()),
    (41,365,"c6d41bd7-4eb5-56d4-9828-57d62e455236",U,R,"Ivan Ishiguri; wartime civil and military names and occupation",
     "Other Japanese surname forms and period records do not identify Ivan's job or connect the full indexed Romanized form with a dated appointment.",
     "Seek original Japanese or Romanized signatures and an independent work chronology.",()),
    (42,365,"73f54e08-234a-5fd8-82b9-5d77a0c843d2",U,R,"Leo Saburo Ishikawa and Saburo Leo Ishikawa; wartime documents",
     "Search results for shorter or differently formed names do not establish the exact three-part form or a named organization.",
     "Obtain a signed name order and dated assignment or occupation before borrowing a namesake's role.",()),
    (43,365,"99855e71-3398-531a-9593-1d111f37c26c",M,I,"Tetsuya Ishimaru; wartime author and archival namesakes",
     "Author and wartime publicity results do not supply a shared identifier or distinguish a named employer from writings. The publication record is not adopted.",
     "Use the original folder to determine which person is represented, and then seek dated work evidence.",()),
    (44,365,"cf3c3ad3-f21a-5843-b205-12d434387246",Q,T,"Newton T. Ishiura and Newton Ishiura; 1942 temple roster and archival context",
     "The temple's own roster identifies Newton Ishiura in 1942, but omits T. and does not establish the relation of that ministry to the OSS filing or identify remuneration.",
     "Obtain the signed middle name and dated OSS file context; verify the appointment and whether it was paid.",("temple",)),
    (45,365,"9e204ff4-5720-5e7e-b283-6de50b00b6bb",M,I,"Roy H. Ishiwari and Roy Ishiwari; WWII records and prior occupation",
     "No reviewer-confirmed occupation source ties the printed middle initial and complete surname to a dated index identity.",
     "Find the original signature, verified age or branch, and an earlier dated work record.",()),
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 363–365",
             locator="Printed p. 225; Barbara Iselin row 35"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; exact and optional leading-zero comparisons, p. 225"),
    ]
    material = (
        ("thai","https://pridi.or.th/th/content/2025/07/2548","เมื่อทหารหาญ ทำงานเสรีไทย ตอน 2",
         "Pridi Banomyong Institute","Pridi Banomyong Institute","2025-07",
         "Chiang Rai section, Free Thai officer อายุส อิศรเสนา ณ อยุธยา; wartime context only",B),
        ("barbara","https://obituaries.salemnews.com/obituary/barbara-iselin-sears-1086017208","Barbara Iselin Sears obituary",
         "The Salem News","The Salem News","2022",
         "Opening biography: 1939 Foxcroft graduation, later Sarah Lawrence attendance and OSS staff service",C),
        ("foxcroft","https://www.foxcroft.org/giving/endowment-funds/honormemorial","Honor/Memorial Endowment for Annual Giving",
         "Foxcroft School","Foxcroft School",None,"Memorial roster, Barbara Iselin Sears, class of 1939",B),
        ("temple","https://www.nishihongwanji-la.org/about-us/ministers-assistants/past-ministers/","Past Temple Ministers",
         "Los Angeles Hompa Hongwanji Buddhist Temple","Los Angeles Hompa Hongwanji Buddhist Temple",None,
         "Newton Ishiura (1942) entry; no indexed initial, salary or OSS dates",B),
    )
    sources.extend(dict(source(P+k,u,t,c,h,d,l,q),access_date=DATE) for k,u,t,c,h,d,l,q in material)
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(
            person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
            next_action=action,manual_review_required=True,archival_review_priority="medium" if pid==BARBARA else "high",
            **({"name_variants":["Barbara Iselin Sears"]} if pid==BARBARA else {}),
        ))
        attempts.append(dict(
            key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=DATE+"T04:23:00-05:00",completed_at=DATE+"T04:29:00-05:00",
            query_text=f"Printed p. 225/{row}: {query}.",query_variant_type="page225_individual_case_review",
            outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
            research_notes=note+(" Sources: "+", ".join(P+k for k in refs) if refs else ""),
            rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    organizations = [
        organization(P+"foxcroft-org","Foxcroft School","secondary school",city="Middleburg",state_or_region="Virginia",
                     normalization_notes="Name retained as in the institutional roster; school attendance is not employment."),
        organization(P+"sarah-org","Sarah Lawrence College","college",
                     organization_id="e2d2f5ec-7671-5169-9259-c6a04b099bbe"),
    ]
    affiliations, claims = [], []
    for key,name,end,prec,statement,evidence,temporal,quality in (
        ("foxcroft","Foxcroft School","1939","Year of graduation; entrance date not established",
         "Barbara Iselin graduated from Foxcroft School in 1939.",
         "The school lists Barbara Iselin Sears with the class of 1939, and the obituary explicitly dates her graduation.",
         "This is education before OSS, not employment or the immediately preceding affiliation.",B),
        ("sarah","Sarah Lawrence College",None,"Attendance after Foxcroft graduation in 1939 and before wartime OSS; no specific term established",
         "Barbara Iselin attended Sarah Lawrence College before wartime OSS staff work.",
         "The obituary places Sarah Lawrence attendance after Foxcroft and before her OSS staff role; graduation is not reported.",
         "The sequence is stated, but no last term, graduation, intervening position or immediate predecessor is established.",C),
    ):
        affiliations.append(dict(
            key=P+key,person_id=BARBARA,organization_key=P+key+"-org",organization_name_as_found=name,role_title="Student",
            relationship_type="student",end_date=end,date_precision=prec,pre_oss_temporal_basis="documented_prewar",
            identity_confidence=H,claim_confidence="high",source_quality=quality,
            publication_status="published",research_notes=temporal))
        claims.append(dict(
            key=P+key+"-claim",person_id=BARBARA,affiliation_key=P+key,claim_type="other_pre_oss_affiliation",
            claim_text=statement,evidence_paraphrase=evidence,identity_match_assessment=BARBARA_ID,
            temporal_assessment=temporal,match_notes=BARBARA_ID,claim_confidence="high",source_quality=quality,
            publication_status="published",sources=[dict(source_key=P+"barbara"),
                dict(source_key=P+"foxcroft",support_type="supports" if key=="foxcroft" else "context_only"),
                dict(source_key=P+"index",support_type="context_only")]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 225 closing reviewer",sources=sources,
                organizations=organizations,affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    data=build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
