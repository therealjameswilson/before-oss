"""Record the thirty remaining individual first reviews on index page 227."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

DATE = "2026-11-30"
P = "b1137-p227-closing-"
OUTPUT = ROOT / "research/evidence-page227-closing_batch-1137_2026-11-30.json"
C = "C_reputable_contemporary_or_scholarly"
U, M, Q = "unresolved", "ambiguous", "probable"
I, R = "needs_identity_review", "requires_archival_review"
ROLF = "ccf0a178-30b8-5846-8ce4-3123373d7469"

# Each entry holds the actual discovery queries, the reason no claim was promoted, and a case-specific next step.
ROWS = (
    (3,366,"a0b6a2b4-1f91-5e55-8b83-325c49aca9b4",M,I,
     "John V Jackson / John Jackson; wartime OSS files and civilian workplace",
     "Historic John Jackson occurrences do not independently verify the V. initial and a dated role on this filing.",
     "Obtain the full signed middle name and two corroborating period details, including service branch or recruiting office.",()),
    (4,366,"428f4c24-f029-5ce1-b187-e6b74b46db07",M,I,
     "Captain Joseph J Jackson / Joseph Jackson; officer roster, wartime work, optional Army field comparison",
     "The optional padded comparison had no hit. The other numbered Joseph Jackson has no matching middle initial or indexed captain rank. No association is transferred.",
     "Check the field type, branch and dated captain's commission before comparing the separate Joseph Jackson file.",("army",)),
    (7,367,"6fcc11a9-9a78-5022-bd37-7ad0ef586539",M,I,
     "Lawrence Jackson and Y1/C, Navy yeoman and prior work",
     "The exact field did not appear in the surviving Army file, which is not a Navy roster. No reviewed naval discovery joins the printed grade and field with a dated assignment.",
     "Compare original Navy muster or transfer entries at the grade and protected field; request an earlier occupation statement.",("army",)),
    (8,367,"969e09eb-d04c-5e51-b4ca-7fa56a40be22",M,I,
     "Margaret E Jackson and Margaret Jackson; wartime federal work and institutional sources",
     "The name and middle initial alone do not distinguish the indexed person from period directory and civil-record namesakes.",
     "Recover the signed full name, geographic context and dated office before matching a workplace.",()),
    (9,367,"855417f2-630d-5302-816d-8bb7744facb1",M,I,
     "Nancy R Jackson and Nancy Jackson; WWII civilian work and earlier employer",
     "The accessible exact-initial discoveries do not place a corroborated Nancy R Jackson in this wartime filing. A later professional listing is excluded.",
     "Establish the signed middle name and recruiting office or historical locality before transferring any occupation.",()),
    (10,367,"0aaabeb5-a64b-52f0-ab93-3bb62e4ba92c",M,I,
     "Robert L Jackson and Robert Jackson; wartime service and dated employment",
     "Same-name air and Army service leads do not tie an exact L. middle name and independent field to this OSS filing.",
     "Obtain a signed full name and two additional service or civilian identifiers.",()),
    (11,367,"11f9f79b-12c7-5fb4-a95c-6be4eadd52f7",M,I,
     "Thomas Jackson; exact-name wartime OSS, historical records and civilian role",
     "Numerous namesakes and no printed middle initial, rank or identifying field make a name-only assignment unsafe.",
     "Find a full signed name, dates and prior locality or unit; require two corroborating details before assigning a role.",()),
    (12,367,"787c455a-e3fb-5602-bfd0-7c7d2b982e68",U,R,
     "Vieta Alice Jackson and Vieta Jackson; wartime records, newspaper and civil work discoveries",
     "The distinctive full printed name was not linked to a dated prior school, office or employer in the material reviewed.",
     "Verify the spelling against the signed file cover and look for a period office or employment statement.",()),
    (13,367,"106cb429-da57-543c-b504-28013d3d8717",M,I,
     "Vincent Jackson, Yeoman; WWII Navy rosters and pre-service employment",
     "The printed grade is evidence about the index, not a dated pre-OSS assignment. Later naval namesakes do not establish his WWII ship or earlier employer.",
     "Obtain an original muster or personnel entry with a protected field and date; check preceding civilian work separately.",()),
    (15,367,"d0da23e5-ed3d-50d6-82b7-a796c3f6ce2c",M,I,
     "Colonel William C Jackson / William C. Jackson; WWII official histories, officer register and prewar occupation",
     "No reviewed register entry agrees on both the short protected field and the printed name. The nearby William Hardin Jackson filing is not merged on rank or surname.",
     "Read the signed middle name, grade and field label; compare with a dated officer appointment or posting.",()),
    (17,367,"addc3c8f-bd9c-521d-89a4-7d316466a58d",M,I,
     "William W Jackson Jr and William W Jackson; wartime rosters, junior suffix and Army comparison",
     "No exact field hit in the pinned Army file. Other William Jackson references do not substantiate the W. initial and junior suffix together.",
     "Verify the signed suffix, full middle name and branch before using a wartime unit or prewar directory.",("army",)),
    (18,367,"0929b5ed-7ff0-5abb-bd98-023e60b9a479",M,I,
     "Willie Jackson; historical exact-name service and pre-OSS workplace searches",
     "Short-name service and civil leads identify multiple people. No record justifies expanding Willie to William or assigning a prior employer.",
     "Read the signed given name, a locality and a service or civilian office in the original file.",()),
    (19,367,"93b1eb42-82b4-526e-bf78-6074803b8294",U,R,
     "Anamerle Jacob and Anna Merle Jacob; archives, WWII civilian employment and spelling variations",
     "The printed one-word given name remains intact. No dated source bridges the spaced alternative or identifies an earlier workplace.",
     "Seek the exact signature, any divided given names and a dated school or work statement.",()),
    (20,367,"9f6a8f11-c716-5240-80f7-e264b328dadd",Q,I,
     "Hans Jacob; German/French translation, Boston radio before June 1942, and checks for a direct OSS connection",
     "The Congressional Record and academic history document an exile translator and broadcaster of this exact name. "
     "The index has no corroborating field or assignment, and those histories do not establish an OSS appointment.",
     "Compare the Box 367 signature, recruiting route, earlier employer and dates with the broadcaster's records; do not assign French or U.S. radio work until linked.",("hans-congress","hans-study")),
    (21,367,"acd20a2b-3c92-5b50-884d-07480eca2b4e",M,I,
     "Lawrence Jacob and Jacob Lawrence; archival WWII and occupational searches",
     "Reversed-name art collection results do not establish that the indexed Lawrence Jacob is the painter or another named person. The short field is not assumed to be an enlisted serial.",
     "Confirm name order, the field's type, and an original dated role or appointment.",()),
    (23,367,"53928af6-4e04-5ca4-bc83-23ae8e2bef97",M,I,
     "Edwin R Jacobs, Edwin Jacobs and M 1/c; Navy wartime rosters and Army field check",
     "No padded Army hit; this does not test Navy coverage. The reviewed namesakes lack the exact grade and field linkage, and no workplace is established.",
     "Read the original rating and protected field; seek a dated Navy muster before decoding an abbreviated rate as a specific assignment.",("army",)),
    (24,367,"31d49c14-5d09-5753-b5b6-fdd7a9b12ecb",U,R,
     "Emily Bendix Jacobs / Emily Bendix; archival newspapers and wartime civilian occupation",
     "The reviewed abbreviated and partial-name results do not substantiate the printed three-part name or any employment. Bendix is not assumed to be a maiden name or employer.",
     "Obtain a signed form and period work or school evidence for the exact person.",()),
    (25,367,"4f8907f0-b865-5e75-ac71-1425ae231f74",M,I,
     "Frank M Jacobs, Frank Jacobs; wartime Army field, service records and prior occupation",
     "The exact protected field returned no surviving Army hit. Dated military namesakes lack an independent link to the indexed middle initial and field.",
     "Verify the field and service branch before identifying a unit or civilian workplace.",("army",)),
    (26,367,"b8f3fc7c-c1ab-5c35-b4b4-f075da22e52d",M,I,
     "George R Jacobs, George Jacobs and Geo. Jacobs; WWII service and prewar work",
     "The exact middle initial and name were not independently bridged to an appointment or dated employer. Other George Jacobs biographies remain separate.",
     "Verify the signed full middle name and dated wartime locality, posting or civilian work.",()),
    (29,367,"6b9fd92d-6362-5d5a-b789-4984052564b0",M,I,
     "Second Lieutenant Stephen T Jacobs / Stephen Jacobs; wartime promotions and prewar work",
     "The six-character field was not treated as an enlisted serial. No verified promotions or officer list joins the rank and identifier to an exact dated earlier unit.",
     "Find an original officer appointment and confirm the format of the field and middle name.",()),
    (30,367,"d24a67d9-09a9-57bb-9f05-f98bb0b37d33",U,R,
     "Willis E Jacobs, Willis Jacobs; wartime military and historical civilian work",
     "The same-name genealogy and cemetery discoveries do not provide a correctly identified wartime occupation or independently corroborated file match.",
     "Use the original file's signature and dates to distinguish period namesakes before assigning a role.",()),
    (31,367,"e4a1fbf6-2efc-5e0e-90ea-b267a57affb2",U,R,
     "Cynthia H Jacobsen / Cynthia Jacobsen; archival WWII civilian work and institutional records",
     "No inspected historical source corroborates the index name and a dated earlier role. Modern name directories are not period evidence.",
     "Check her full middle name and any cited period personnel, school or employment document.",()),
    (33,367,"cd576888-3115-51d9-95e3-e6699cb04f16",M,I,
     "Second Lieutenant Erling R Jacobsen, Erling Jacobsen; WWII service, Norwegian and U.S. roster leads",
     "None of the reviewed historic name discoveries establishes a signed R. expansion, branch, and original OSS linkage. Nationality is not inferred.",
     "Request the signed name, branch and commission, then cross-check the dated assignment and any civilian role.",()),
    (34,368,"c1cdbdb8-caf2-5549-ba51-76de24c9539c",U,R,
     "Hans John Jacobsen and Hans J Jacobsen; wartime service and civilian occupation",
     "Shorter first-name forms in service and civilian discovery results do not disambiguate the exact index person before OSS.",
     "Verify the signed order of given names and obtain a specific wartime organization or dated prior workplace.",()),
    (35,368,"588dd91c-cb3b-55dd-a10a-ffc9ad82ddf1",M,I,
     "Harold B Jacobsen and Harold B Jacobson; two printed files and the wartime Army lead",
     "This Box 368 row has no protected field. The separate Box 367 record does, but it produces the Jacobson spelling in the Army file. Neither row is merged or assigned that occupation.",
     "Examine both signed file covers and dated corroborators, preserving the two index rows.",("army",)),
    (39,367,"6d286a55-b530-563a-9e6e-5eebc1d287ba",M,I,
     "Midred C Jacobsen and Mildred C Jacobsen; wartime directories, official and newspaper checks",
     "The PDF prints Midred. An added L is a search lead, not a correction; none of the reviewed namesakes verifies this field and dated employment.",
     "Read the signed given name, middle initial and earlier work record before altering the interpreted identity.",()),
    (42,368,"dfae9858-ff82-5273-a019-6c270abac1d9",U,R,
     "Irene E Jacoby / Irene Jacoby; wartime occupation, newspapers and institutional references",
     "The time-appropriate shorter-name leads do not verify the E. initial and a dated association with this filing.",
     "Identify the signed full name and dated office or personal history form; do not transfer a namesake's role.",()),
    (43,368,"0c0e9441-6359-5cec-b3d6-d4cc7a7c08e4",M,I,
     "Karl W Jacoby, Karl Jacoby and Carl W Jacoby; wartime service and prior profession",
     "Older scholar names and similar Jacoby entries do not verify a W. middle name, wartime identity or employer. Nationality is unresolved.",
     "Obtain the signed original form, dates and a corroborating service or recruitment record.",()),
    (44,368,"77d0151b-11c2-5fff-be4a-fbde5473330f",U,R,
     "Lois Jacoby; WWII OSS and historical employment and institutional discoveries",
     "No inspected item independently connects the printed name to a dated office, school or earlier employer.",
     "Locate the personnel-history form or a full signed name with dated recruiting office and prior employer.",()),
    (45,368,ROLF,Q,I,
     "Rolf Jacoby / Rolf R Jacoby; WWII intelligence and Army entry, Goddard College, later official roster, and Germany namesake",
     "A published obituary describes the later U.S. information officer's pre-Army Goddard College teaching. An exact-name 1941 Army entry corroborates the year and a music occupation, "
     "but neither its full nor padded field matches the index. Separate Hamburg records document a wartime namesake with a different chronology. No employer is assigned.",
     "Obtain the Box 368 signed identifying field and original intake or commission, compare the 1941 Army entrant and 1950s diplomat, and check early Goddard records if identity is bridged.",
     ("army","codes","jacoby-obit","jacoby-roster","jacoby-hamburg","goddard-aid")),
)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 366–368",
             locator="Printed p. 227, case-specific row and box"),
        dict(army,key=P+"army",access_date=DATE,
             locator="Pinned ASNEF.FIN.DAT; exact and optional padded comparisons; case-level same-name follow-up"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 171, printed p. X, category 0-24"),
    ]
    material = (
        ("hans-congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1945-pt8/pdf/GPO-CRECB-1945-pt8-4.pdf#page=95",
         "Congressional Record: October 24, 1945",None,"U.S. Government Publishing Office","1945-10-24",
         "Printed p. 10332 (physical p. 95), biography of the wartime broadcaster Hans Jacob; no direct link to RG 226",A),
        ("hans-study","https://ojs.utlib.ee/index.php/methis/article/download/23321/17797",
         "Multilingualism and Translation: A Case Study on Exile Periodicals (1933–1945)","Julija Boguna",
         "Methis, University of Tartu","2023","Section 2.1, Hans Jacob (1896–1961); candidate background only",C),
        ("jacoby-obit","https://www.washingtonpost.com/archive/local/1989/05/10/francis-x-dooley-67-dies/be7952e8-3f9b-4a8b-bc55-fe5b3a628a8f/",
         "Rolf Jacoby, USIA Official","The Washington Post","The Washington Post","1989-05-10",
         "Rolf Jacoby subsection; Goddard, Army and intelligence chronology without a direct OSS filing link",C),
        ("jacoby-roster","https://www.govinfo.gov/content/pkg/SERIALSET-11576_00_00-290-1826-0000/pdf/SERIALSET-11576_00_00-290-1826-0000.pdf#page=7",
         "Foreign Service Officers and Employees in Korea","U.S. Senate","U.S. Government Publishing Office",None,
         "Physical p. 7, Rolf Jacoby cultural affairs listing; postwar candidate corroboration only",A),
        ("jacoby-hamburg","https://www.stolpersteine-hamburg.de/en.php?BIO_ID=2564&MAIN_ID=7",
         "Stolpersteine in Hamburg: Jacoby family biographical notes",None,"Stolpersteine in Hamburg",None,
         "Rolf Jacoby subsection; distinctly different wartime chronology; do not transfer the biography",B),
        ("goddard-aid","https://vermonthistory.org/documents/findaid/pitkin.pdf",
         "Royce Stanley “Tim” Pitkin papers",None,"Vermont Historical Society",None,
         "Scope and Content, founding Goddard president's office files from 1938; archive lead only, not proof of employment",B),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in material)
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T05:03:00-05:00",completed_at=DATE+"T05:12:00-05:00",
                             query_text=f"Printed p. 227/{row}: {query}.",query_variant_type="page227_individual_case_review",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 227 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
