"""Save the last 25 page 218 first reviews, with a source-based Howley pathway."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1128-p218-closing-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 218 closing reviewer"
OUTPUT = ROOT / "research/evidence-page218-closing_batch-1128_2026-11-30.json"
HOWLEY = "f172fa49-93eb-5a03-bd3e-d973403a4a89"
HOWLEY_ID = ("Princeton and Harvard Law both identify the same lawyer and his OSS service. The 1937 federal district court and "
             "1941 Supreme Court report place him alongside William Donovan in the same litigation; a dated OSS personnel report names John Howley.")
HOWLEY_TIME = ("The district court uses the wartime partnership name; Princeton says Howley moved from the firm into OSS, and Harvard confirms both roles. "
               "The reported sequence supports the last civilian employer. The exact effective day and any separate Navy appointment order are not established.")
U, A1, H = "unresolved", "ambiguous", "high_confidence"
ID, ARC = "needs_identity_review", "requires_archival_review"

# Box, row, person ID, distinct query, disposition, observed limitation, follow-up and consulted documents.
REVIEW_ROWS = (
    (351,1,"a1057d9f-841a-5c19-a485-cdb2ef933b25","Eddie M. and Eddie Hovland; T-5; Army and prewar trade",U,ARC,
     "The exact protected eight-character Army search returned no evidentiary match. A wartime veteran named Elmer Hovland cannot be substituted for Eddie M.",
     "Check the firm or occupation on original service papers under the indexed T-5 grade.",("army","elmer")),
    (351,2,"27072102-452a-51d8-97b7-5a357e9a61aa","Leo J. and Leo Hovland; WWII job and protected Army entry",U,ARC,
     "No exact protected Army comparator was recovered. Published results returned different first names or split Leo and Hovland between two people.",
     "Confirm the full middle name and original service number privately before pursuing a city or county occupational record.",("army",)),
    (352,3,"60ec721c-4aa6-563d-aa5c-58ece162a2e0","Franz Karl, Franz Carl and Karl Franz Howanietz; Austrian archives and occupation",A1,ID,
     "The note cell ends in the fragment docume. Same-surname painter results give shorter or different given names; none links that occupation and the box filing.",
     "Read the complete note or correspondence in Box 352 and verify nationality, given names and occupation before selecting an Austrian record.",()),
    (352,5,"32f8fefd-49da-53a3-b0a3-467839c32355","Arthur D. Howard, Dr. Arthur Howard; physicians, faculty and wartime assignments",A1,ID,
     "The title Dr. is printed in the given-name cell. It does not identify a field or employer; the wartime medical and academic records found do not resolve the common name.",
     "Seek the signed full name, specialty and institution before narrowing a professional directory.",()),
    (352,12,"3b70c8dd-93f3-5776-af1e-efdc772dfbbe","James Howard; WWII namesakes, air service and OSS",A1,ID,
     "The Museum of Flight holds James Howell Howard’s distinct Army Air Forces papers. The nearby James R. filing has a different field and stated initial, and neither equivalence is established.",
     "Compare both Box 352 folders for signed initials, grade and branch; keep them separate.",("fighter",)),
    (352,14,"53c68015-cfed-517e-a5fe-1b77347905c1","John C. Howard; contemporary WWII formations, press and occupational sources",A1,ID,
     "The private field is shorter than a standard Army enlisted comparison. Same-initial military rosters and records with different surname order do not establish a link.",
     "Determine the private field's record type and corroborate grade and posting on the original cover.",()),
    (352,15,"feb9add5-fca7-5e00-936e-a9214de7a473","Joseph C. Howard; WWII office and earlier employment",A1,ID,
     "Searches produced other Joseph C. names or Howard without the same initials. The short protected field cannot be treated as a zero-padded Army enlisted number.",
     "Seek branch and local identity from the original folder before comparing namesake service files.",()),
    (352,16,"cae88a04-9250-5a0d-a546-253fa37f1653","Lee P. Howard; wartime officer lists and civilian occupation",A1,ID,
     "Wartime results include unrelated Howard names whose Lee or P. is not in the same field. The box row supplies no branch or grade to confirm an earlier role.",
     "Check the original record type and full middle name; only then compare officer, naval or civilian directories.",()),
    (352,17,"49ded548-00da-5559-a74a-ff9ae8e039e8","Lillie V., Lillie and Lily Howard; period directory and wartime work",A1,ID,
     "Same-initial historical index and family-history leads do not include a verified workplace, secondary identifier, or OSS connection.",
     "Look for a departmental title or a full middle/maiden name in the dossier before checking local work records.",()),
    (352,18,"1bedc003-fd8f-5c6f-9fd3-881e9ea593d1","Nannie G. and Nannie Howard; wartime employers and correspondence",A1,ID,
     "A result with a different middle name is not a documented initial variant. The available records do not link a dated affiliation to this name and filing.",
     "Verify the full middle name and whether it is a prior surname; then check dated personnel sources.",()),
    (352,19,"be248234-aad8-527b-8e51-eb4bf95706db","Ruth V. and Ruth Vivian Howard; wartime civil employment and 1940 indexes",A1,ID,
     "The exact initials occur in different cohort and census discovery results. Neither that overlap nor a modern person directory links the prewar identity.",
     "Obtain an independent age or wartime agency role before choosing a candidate census transcription.",()),
    (352,20,"0e48abdb-4a9a-533a-ab83-92174d2ee7f3","Willing Howard and Howard Willing; archival and newspaper variants, WWII employer",U,ARC,
     "Willing is visibly in the given-name cell. Search returns surname Willing or separated terms, not a confirmed reversal or prewar job.",
     "Check whether the personnel jacket expands or reverses the two names; do not assume William.",()),
    (353,23,"77598822-2ecd-52b5-9fd0-4b3938611f23","Joseph C. Howe; Joseph Howe; military and prewar occupation without Howard",A1,ID,
     "Other Howe and Howard entries do not supply a matching initial plus unit or occupation. No role from the nearby George or Quincy Howe profiles is shared.",
     "Obtain a signed middle name and wartime posting before searching early employment.",()),
    (353,25,"c8cc414a-68d0-5d06-bb9a-29e39d3dc4d4","Ambrose D. Howell; Ambrose Howell; Army officer registers and prewar employer",U,ARC,
     "The short private field was not matched against standard eight-character enlisted cards. Howell and Ambrose results in general muster listings do not establish this particular name.",
     "Check the protected field's type, date, grade and full middle name in the original file.",()),
    (353,26,"e21eecd8-a02a-543e-89ff-86b9ab85be79","Anna D. Howell and Anna Howell; historical records and occupation",A1,ID,
     "Older Anna Howell results lack the middle initial, and a modern exact-name listing is not wartime evidence. No employment is carried forward.",
     "Find full or maiden name and a dated assignment before using directory comparisons.",()),
    (353,27,"73458484-3f19-5c5f-91f7-f2166d9f1351","Beatrice Howell; work and institutions, wartime or postwar UN and newspaper leads",A1,ID,
     "A 1940 college paper and a postwar United Nations record mention Beatrice Howell, but the records do not connect the people or establish an OSS match. The UN role cannot be projected back.",
     "Find a wartime role or middle name and verify it against the original Box 353 materials.",("beatrice-college","beatrice-un")),
    (353,29,"78e9c8d0-3889-5bb8-9951-8f881aa23c52","Davis A. Howell; Davis Howell; wartime archival and civilian occupational sources",U,ARC,
     "Many searches return Davis and Howell as separate names; no reviewed result identifies the exact combination with an independently dated employment role.",
     "Check for a misfiled forename or alternate signed form in the personnel folder.",()),
    (353,30,"41dc10dd-9f45-53e3-a0a7-ec4390769cbf","Eugene L. Howell; Eugene Howell; wartime records and agencies",A1,ID,
     "The Nevada state register concerns a much earlier officeholder without a matching wartime record. The private index field is shorter than a standard Army enlisted comparison.",
     "Resolve the service or office identification before comparing the civilian directories.",("nevada",)),
    (353,32,"c937f528-7393-57c8-b417-289ebba6eee1","Louise D. Howell and Louise Howell; wartime directories and employment",A1,ID,
     "A 1942 city-directory query juxtaposes unrelated names or entries for another first name and initial, not a dated employment record for the indexed person.",
     "Find the middle or prior surname and wartime appointment; don't use another household's employer.",("ithaca",)),
    (353,33,"9a0ad5ce-6edc-5a11-90d0-b7821f1f1761","Martha Elizabe and Martha Elizabeth Howell; college and wartime records",A1,ID,
     "The rendering ends with Elizabe. An Auburn publication names a Martha Elizabeth Howell, but the excerpt does not tie the encounter or an appropriate date to the OSS filing.",
     "Confirm the full given name, wartime occupation and chronology before attributing the school record.",("auburn",)),
    (353,38,"3a266cdb-eaa1-5049-9757-58120d115fdb","Frederick R. Howlett and Frederick Howlett; WWII Army, navy/merchant and occupation",A1,ID,
     "Older cemetery and alternate-initial wartime names do not match the short protected field or provide a dated prewar employer for this filing.",
     "Verify the protected record type, signed name and possible overseas assignment first.",()),
    (353,39,"6628e7f5-7474-5c45-b0c1-38b6c05388b0","Katherine L. Howlett, Katherine Howlett and Catherine Howlett; wartime occupation",U,ARC,
     "Searches returned later names or unmatched variants without evidence that Catherine and Katherine identify the same wartime person.",
     "Check an earlier signed name or personnel appointment before assigning any occupational record.",()),
    (353,40,HOWLEY,"John Howley; Harvard and Princeton memorials; 1937 and 1941 Dewar litigation, wartime OSS personnel report",H,"verified_employer_found",
     HOWLEY_ID+" "+HOWLEY_TIME,"Find the exact OSS reporting date and applicable Navy commission orders.",("howley-princeton","howley-harvard","howley-dewar","howley-scotus","howley-oss","howley-dartmouth")),
    (353,44,"b4728f92-c0d8-5a86-9d46-acf9d50d76b2","Eugene Frankl and Eugene Franklin Hoyt; WWII personnel, rank and civilian work",A1,ID,
     "The PDF ends the given-name field in Frankl. No reviewed source corroborates an expansion or matches the shorter private field to a dated role.",
     "Identify the full middle element and record type in the original personnel file before expansion.",()),
    (354,46,"4db1ace7-c983-5949-b865-e5de35d4bd71","Alexander and Aleksandar Hrabovski; Hrabovsky/Hrabovský variants; sergeant and WWII",U,ARC,
     "The row clearly prints sergeant. Transliterated surname results do not establish a country, branch, employment or specific wartime identity from the shorter field.",
     "Review Box 354 for original-language spellings, citizenship if relevant to identity, and unit before using foreign and U.S. sources.",()),
)


def build():
    index, army, *_ = official()
    src = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 351–354",
                locator="Printed p. 218; name and rank cells visually checked, protected values omitted"),
           dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT, two unmatched exact enlisted comparisons on this page")]
    sources = (
        ("elmer","https://surfnewmedia.com/sites/default/files/2025-09/091825_ROCKCSTARH%20updated.pdf",
         "Rockaway newspaper, September 18, 2025","The Wave","The Wave","2025-09-18","WWII account names Elmer Hovland; comparison only",C),
        ("fighter","https://archives.museumofflight.org/repositories/2/resources/632","James H. Howard Fighter Ace Collection",
         "Museum of Flight Archives","The Museum of Flight",None,"Biographical note, James Howell Howard namesake and aviation service",B),
        ("beatrice-college","https://libservices.albright.edu/media/com_abidigitalassets/pdf_preview/96/37/C8/9637C8DE54A1D10/pre_9637C8DE54A1D10.pdf",
         "Albright College student newspaper, April 23, 1940 issue","Albright College student newspaper","Albright College Library","1940-04-23",
         "Beatrice Howell mention, no OSS link",C),
        ("beatrice-un","https://digitallibrary.un.org/record/828429/files/E_2247%26E_CN-5_287-EN.pdf","United Nations Social Commission record E/2247 and E/CN.5/287",
         "United Nations","United Nations Digital Library",None,"Roster names Beatrice Howell after the war; not a pre-OSS source",A),
        ("nevada","https://epubs.nsla.nv.gov/statepubs/epubs/255249-1940.pdf","Report of the Nevada Secretary of State",
         "Nevada Secretary of State","Nevada State Library, Archives and Public Records","1940","Historic officeholders table; comparison only",A),
        ("ithaca","https://www.tcpl.org/sites/default/files/content/archive/ICD_1942L-Z.pdf","Ithaca City Directory, 1942, L–Z",
         "Ithaca City Directory","Tompkins County Public Library","1942","Alphabetical directory searched for matching names only",C),
        ("auburn","https://content.lib.auburn.edu/digital/api/collection/gloms/id/47857/download","Glomerata collection: Undergraduate listings",
         "Auburn University","Auburn University Digital Library",None,"Glomerata item 47857; expanded name candidate only",B),
        ("howley-princeton","https://www.princeton.edu/~paw/archive_new/PAW00-01/11-0307/memorials.html",
         "Princeton Alumni Weekly memorials: John Howley ’29","Princeton Alumni Weekly","Princeton University","2001-03-07",
         "John Howley entry; law practice and reported move into OSS",B),
        ("howley-harvard","https://hls.harvard.edu/today/in-memoriam-spring-2001-bulletin/","Harvard Law Bulletin: In Memoriam, Spring 2001",
         "Harvard Law Bulletin","Harvard Law School","2001","John Howley ’32 entry; confirms both law firm association and OSS",B),
        ("howley-dewar","https://www.leagle.com/decision/193799918fsupp9811739","United States v. Dewar, 18 F. Supp. 981",
         "U.S. District Court for the District of Nevada","Federal Supplement, reproduced by Leagle","1937-04-08",
         "Printed p. 981, appearances for defendants; John Howley with Donovan, Leisure, Newton & Lumbard",A),
        ("howley-scotus","https://www.govinfo.gov/content/pkg/USREPORTS-313/pdf/USREPORTS-313-354.pdf","Brooks v. Dewar, 313 U.S. 354",
         "Supreme Court of the United States","U.S. Reports, GovInfo","1941",
         "Appearances for respondents; same litigation and John Howley with William J. Donovan",A),
        ("howley-oss","https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100140006-3.pdf","OSS Activities, February 1944",
         "Office of Strategic Services","CIA FOIA Electronic Reading Room","1944-02",
         "Significant Appointments and Personnel Actions, February 14 entry names John Howley",A),
        ("howley-dartmouth","https://archive.dartmouthalumnimagazine.com/article/1943/2/1/letters","Dartmouth Alumni Magazine, Letters, February 1943",
         "Dartmouth Alumni Magazine","Dartmouth College","1943-02",
         "Carl E. Newton biographical notice, names the firm under its contemporary Lumbard wording; no direct employee claim about Howley",C),
    )
    src.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in sources)
    # Some case notes cite source register IDs only to record rejected comparisons;
    # they do not become public career claims.
    people, attempts = [], []
    for box,row,pid,q,ident,status,note,action,refs in REVIEW_ROWS:
        action = f"Review Box {box}. {action}"
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=note,research_status=status,
                           manual_review_required=pid!=HOWLEY,next_action=action,archival_review_priority="low" if pid==HOWLEY else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 218/{row}: {q}.",query_variant_type="page218_exact_variant_and_archival",
                             attempt_number=1,started_at=DATE+"T02:04:35-05:00",completed_at=DATE+"T02:21:00-05:00",
                             outcome="source_reviewed",sources_reviewed=1+len(refs),research_notes=note,next_action=action,
                             research_agent_version=VERSION))
    firm = dict(key=P+"firm",organization_id="4c180026-8a07-5d3a-807e-b7cd548ef418",
                canonical_name="Donovan, Leisure, Newton and Lumbard",historical_name="Donovan, Leisure, Newton and Lumbard",
                aliases=["Donovan, Leisure, Newton & Lumbard"],organization_type="law firm",sector="law",
                city="New York",state_or_region="New York",country="United States",
                normalization_notes="The period name in the Harvard Law School, court and Dartmouth sources is preserved. No later firm name is substituted.")
    aff = dict(key=P+"howley-firm",person_id=HOWLEY,organization_key=P+"firm",organization_name_as_found="Donovan, Leisure, Newton & Lumbard",
               employer_name_status="named",role_title="Lawyer",occupation="Lawyer",relationship_type="employment",
               date_precision="Court appearances in 1937 and 1941; transition to wartime work described retrospectively, exact dates unknown",
               city="New York",state_or_region="New York",country="United States",last_civilian_pre_service=True,
               pre_oss_temporal_basis="strongly_date_bounded",identity_confidence=H,claim_confidence="high",source_quality=A,
               publication_status="published",research_notes=HOWLEY_TIME)
    claim = dict(key=P+"howley-claim",person_id=HOWLEY,affiliation_key=aff["key"],claim_type="last_civilian_pre_service",
                 claim_text="John Howley practiced with William Donovan’s law partnership before his wartime OSS service.",
                 evidence_paraphrase=HOWLEY_TIME,identity_match_assessment=HOWLEY_ID,temporal_assessment=HOWLEY_TIME,
                 publication_status="published",source_quality=A,claim_confidence="high",match_notes=HOWLEY_ID,
                 sources=[dict(source_key=P+k,support_type="supports" if yes else "context_only") for k,yes in
                          (("howley-princeton",True),("howley-harvard",True),("howley-dewar",True),("howley-scotus",True),
                           ("howley-oss",False),("howley-dartmouth",False),("index",False))])
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=src,organizations=[firm],person_updates=people,
                research_attempts=attempts,affiliations=[aff],claims=[claim])


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
