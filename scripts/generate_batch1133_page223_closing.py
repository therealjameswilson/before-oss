"""Save the remaining 32 individual page 223 review outcomes."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1133-p223-closing-"
OUTPUT = ROOT / "research/evidence-page223-closing_batch-1133_2026-11-30.json"
I, R, T, F = "needs_identity_review", "requires_archival_review", "needs_temporal_review", "conflicting_sources"
U, M, Q, H, X = "unresolved", "ambiguous", "probable", "high_confidence", "conflicting"
ICARDI = "a27145c9-546e-59b0-97dc-1dae2a2a7321"
ICARDI_MATCH = (
    "The declassified memorandum names Lt. Aldo Icardi with his wartime role and gives his age and Pittsburgh origin. "
    "The Orlando Sentinel obituary names Aldo Lorenzo Icardi, matching the indexed L., and corroborates Pittsburgh, "
    "the 1921 birth cohort and OSS service. The rank and unusual first and last name distinguish this filing."
)

# n, box, stable person ID, identity, status, query, outcome, next question, reviewed evidence keys
CASES = (
    (1,360,"5b9ddef0-017f-5bd6-8b88-9aac770aef05",M,I,"Lillian S. Huyck; wartime and directory searches with the S. initial",
     "The adjacent Lillian Huyck has no middle letter. The shared box and surname are not an identity bridge, and the period searches did not establish a named job for the S. entry.",
     "Compare the two folder covers and recover her signed middle name and earliest dated role.",()),
    (2,360,"23f3aeff-f80a-51f4-8593-bd6fed6f0448",M,I,"Lillian Huyck; compare nearby Lillian S. Huyck and wartime context",
     "The file omits the S. initial; nothing reviewed establishes that the two separately printed rows belong to the same woman. No employment is transferred from the other entry.",
     "Find a cross-reference or match on a non-name identifier before consolidation.",()),
    (3,360,"bec61959-7519-5717-ac5b-dea77d66fc17",Q,I,"Martin T. Huysman; padded Army comparison, Signal Corps officer candidate roster and namesake obituaries",
     "The padded protected field did not return a surviving Army enlistment row. The 42-09 Signal Corps roster lists Martin T. Huysman, New York, but does not independently tie that service to the index or date a previous job. The younger same-name Navy veteran is not used.",
     "Test the printed field against the original Signal Corps roster or service record and establish the chronology before attaching it.",("army","ocs")),
    (4,360,"184f8959-e91f-509c-8d98-7573388b7fd0",Q,I,"Jerome S. Hyams, Jerry Hyams; wartime film sales and broadcasting directories",
     "The 1956 broadcasting annual lists a Jerome S. Hyams as a film distribution executive. Its date and lack of a period military or civilian identifier prevent use as pre-OSS evidence.",
     "Find a prewar trade listing matched to a location or title in the original dossier.",("hyams",)),
    (5,360,"c96af13c-b92e-5ee0-87b5-282ea72a6c8c",M,I,"Betty L. Hyatt, Betty Hyatt; wartime work and dates",
     "Same-name biographical findings do not corroborate this listing; one indexed modern obituary candidate was born too late to support a wartime career. No earlier job is assigned.",
     "Obtain a signed expansion of the middle initial and wartime work location.",()),
    (6,360,"1df49262-5588-50c1-a702-2ec84f59058a",U,R,"Clifton H. Hyatt and Clifton Hyatt, 1940 employment and WWII records",
     "No individual dated role is tied to this H. initial or to the indexed person. Jack D. and James D. Hyatt are not identity or occupation evidence.",
     "Locate the original name expansion and dated staff or unit registration.",()),
    (8,360,"3792390b-39bf-5fda-a3f9-4621ba853c45",M,I,"James D. Hyatt and Jim Hyatt; WWII service, directory and biography",
     "No matched period occupation or office separates the exact indexed person from similarly named service candidates. Jack D.'s Army entry is not assigned to James.",
     "Identify branch and wartime location or full middle name before linking a source.",()),
    (10,360,"f94bbbd8-9182-508e-bbb5-a7671f167e38",M,I,"Major George A. Hyde, George Hyde; wartime officer and employer",
     "The rank and middle initial were not corroborated together in a dated predecessor record. Other Hyde officers and the civilian Henry B. filing were excluded.",
     "Identify branch and obtain a dated appointment or earlier unit.",()),
    (12,360,"727fa620-5299-5730-9fb4-dd47d4a9a586",M,I,"John A.L. Hyde and John A L Hyde; wartime role and archival directories",
     "The initials appear together in the source row, but reviewed discoveries did not establish a distinctive expansion or earlier dated employer. Other John Hyde records cannot be substituted.",
     "Read a signed full name and wartime posting before comparing directories.",()),
    (14,361,"7b4b44b8-c28a-5887-be0a-0d433c7e2b0c",M,I,"Marjorie H. Hyde and Marjorie Hyde; wartime occupation and directory",
     "Same-name burial or biographical discoveries provide neither a wartime identity bridge nor employment. No place or employer is inferred.",
     "Look for an original signed name, locality and any documented alternate surname.",()),
    (15,361,"09a8d625-8a59-55c7-ac24-d221dc7e941c",M,I,"Stanley E. Hyde and Stanley Hyde; Army, civilian record and 1942 work",
     "No dated unit and employer were linked to this combination of forename, initial and surname. A neighboring Hyde entry does not corroborate identity.",
     "Recover the full middle name and branch or wartime department.",()),
    (17,361,"acf92edb-a3e7-5bab-9777-5b6f8ad28309",M,I,"Robert L. Hyder and Robert Hyder; WWII roster and civilian career",
     "Different initial or no initial in wartime namesake discoveries. The nearby Harry V. Hyder Jr. and his protected Army match cannot be applied here.",
     "Obtain the original middle name and unit or age, then check period directories.",()),
    (18,361,"7ac48a96-d0b2-583d-bb44-223aec752424",U,R,"Major Donald M. Hykes; wartime assignment and profession",
     "The printed officer-form field is shorter than an enlisted Army identifier and was not forced into an enlisted comparison. No dated result corroborated the M. initial, rank and earlier role together.",
     "Locate a signed Army appointment or transfer. Check whether the printed field is an officer serial.",()),
    (20,361,"892eb320-f009-5749-9146-aba884a5c274",M,I,"Frances A. Hylden, Frances Hylden; wartime work and federal files",
     "The original spelling is Hylden. The regional surname results that do not show the same given name, initial and work dates do not establish earlier employment.",
     "Read her signed name and wartime department before linking a regional directory.",()),
    (21,361,"6bd79cad-d267-5d90-8b9e-b2f4decd202a",U,R,"Blossom Hyman; wartime civil service and newspaper",
     "The distinctive given name did not yield a sourced workplace tied to the OSS context. Namesake results lacking date or affiliation are not adopted.",
     "Check a signed name, wartime duty and any documented alternative surname.",()),
    (22,361,"e954535e-0a97-5525-a7d9-f27c974a94c6",M,I,"Julia E. Hyman and Julia Hyman; 1940 directories and wartime work",
     "The indexed E. initial and absence of a location prevent attaching an unqualified same-name result. No clerical occupation is inferred.",
     "Obtain employer, location or a dated departmental record from the folder.",()),
    (23,361,"c2acd1f4-4b09-534e-bfd5-a6ce2db28222",M,I,"Ruth S. Hyman and Ruth Hyman; wartime employment and archival lists",
     "Namesake or burial discoveries do not date a role or establish the S. initial in the OSS setting. No civil-service agency is assigned.",
     "Identify a period city or a signed middle name to distinguish the separate Ruth Hyman results.",()),
    (24,361,"3a9729c2-8bac-5769-941d-38dad3793c6b",M,I,"Enice L. Hymel, Eunice L. Hymel; WWII and Louisiana records",
     "The printed first name is Enice. The spelling variant was searched, not treated as a correction. Surname and cemetery discoveries do not give a wartime occupation for this entry.",
     "Compare a signed first name, location and dated occupation in the original dossier.",()),
    (25,361,"c53ae940-c65a-5e04-b9ba-62d11610f3f2",M,I,"Helen Hymowitz; WWII names and dated employment",
     "No printed initial, rank or employment anchor distinguishes the listed person from same-name directory findings.",
     "Find a middle name and period department or locality.",()),
    (26,361,"bb68ed1d-2950-5915-be3b-3ac755468265",X,F,"Peter Hyun Jr.; protected Army lookup, MIS roster and theatre sources",
     "The publisher and the Los Angeles Times corroborate a Peter Hyun's prewar theatre work and later Army role. The merged MIS register's protected field for Peter Hyun differs from the index, and the register omits Jr. The exact indexed field was not in the surviving Army file. Do not assign that career or change either field.",
     "Compare the original folder, enlistment and MIS record for a signed suffix and any documentary correction.",("army","mis","hyunbook","hyuntimes")),
    (29,362,"7bde3087-21b8-5f8b-8598-1860ab86da5c",M,I,"Henry Ibsen and Henry Ibsen wartime service; prewar job and Norwegian-language clues",
     "No additional identifier corroborated an employer or branch. The better-identified adjacent Kai I. Ibsen is not substituted.",
     "Recover signed full name, branch and language or unit clues separately from the Kai I. file.",()),
    (31,362,ICARDI,H,T,"First Lieutenant Aldo L. Icardi, Aldo Lorenzo Icardi; declassified chronology and Pittsburgh law enrollment",
     ICARDI_MATCH+" The declassified memorandum places his law studies before entering service. The contemporaneous report identifies the school and says he completed his law studies after the war.",
     "Confirm degree and attendance dates, final pre-OSS assignment and any separately documented civilian employer.",("icardimemo","icarditime","icardiobit")),
    (32,362,"e0a0af98-6390-58d5-a9b5-0ce48016a342",U,R,"Kenneth W. Ice and Kenneth Ice; WWII Army and prewar employment",
     "The index field is nine digits; no documentary basis was found for dropping a particular digit. Similar service returns do not establish a corrected field or earlier career.",
     "Transcribe the original folder or service card before attempting a corrected field comparison.",()),
    (34,362,"b7b1468c-ef99-5bb1-93ab-e67c2af0c58f",M,I,"Masao Igasaki; wartime camp records and dated civilian or service role",
     "A same-name later utilities biography does not constitute a pre-OSS career. The camp-directory lead could not be inspected in this environment, and wartime press discovery did not link a job to the index.",
     "Use Box 362 to establish dates and identity and then revisit contemporary Japanese American archives.",()),
    (35,362,"31bf0907-2700-5775-9b8c-d59bd5ef9051",Q,I,"Iredell W. Iglehart; Army identifier and Princeton memorial",
     "The Army bulk field was not found. Princeton reports Kent School and a year of Army service before college for an exact unusual name, but not the grade, matching field, date or source-to-OSS link.",
     "Compare an Army service document with the indexed T/3 grade and obtain the date of Kent attendance and any wartime predecessor.",("army","iglehart")),
    (38,362,"c8450302-6fa0-5765-a46d-ad05b48108dd",Q,I,"Hideo Ikeda; MIS support roster and WWII period records",
     "The merged MIS registry identifies a Hideo Ikeda in support status. The index row has no service field for comparison, and the roster does not name an earlier job or establish his OSS relationship.",
     "Find an original intake or service-number linkage. Do not use Chiyoki Ikeda's separate history.",("mis",)),
    (40,362,"f3e120c6-5295-56c1-878e-78bac102bedc",M,I,"William M. Ikert; Army comparison and alternate Ikert searches",
     "The protected eight-digit field had no exact match in the surviving Army file. Cemetery and later surname results provide no independently matched initial and wartime occupation.",
     "Verify the protected field and identify the unit or earlier employer from a primary file.",("army",)),
    (41,362,"d045a445-4d83-589a-a986-9bd68e939def",U,R,"Yoshiaki Ikeuchi and Ikeuchi; wartime American and Japanese-language records",
     "The exact Romanized name has no corroborating grade, field or employment. An unrelated business with a similar spelling is not an employer.",
     "Recover a signed original spelling or documented name in Japanese plus a period appointment.",()),
    (42,362,"48f15b87-7212-5db8-ad63-3308e2b2d425",M,I,"George W. Ikola and George Ikola; Army comparison and Pacific Northwest occupational findings",
     "No exact Army bulk field hit. Same-surname census and lumber litigation discoveries do not match a second full name clue and cannot establish his employer.",
     "Verify the protected field and find unit or county before linking a workplace.",("army",)),
    (43,362,"4a203253-2279-5c19-b46d-95092aa6d743",U,R,"Charles C. Ilgard, Charles Ilgard; wartime records under the printed spelling",
     "Ilgard is the visually checked surname. No exact dated employment, service linkage or justified spelling variation was found.",
     "Find an original signature and dated wartime office or unit before using variant forms.",()),
    (44,362,"7e28860e-cbd8-599a-89c5-a778af2e486d",Q,T,"Howard M. Imazeki; Walerga Wasp and wartime Office of War Information",
     "Pacific Citizen identifies the Walerga Wasp publisher in June 1942; the November 1946 account reports wartime OWI employment without start or end dates. Neither establishes the indexed man's OSS intake or the sequence. The camp publication's payroll status is not inferred.",
     "Compare the Box 362 file with a dated OWI personnel appointment and determine the Walerga editorial role's terms.",("imazeki42","imazeki46")),
    (45,362,"4acbb74d-ae25-5abb-8e1b-f6dc44ced9e2",Q,I,"Aiko Anna Imazu, Aiko Imazu; wartime and prewar art records",
     "Densho describes an Aiko Imazu as an artist but does not give the full Anna name, name a prewar employer or tie the person to the OSS index. Eddie's studio job is not assigned to Aiko.",
     "Find a documentary full-name link and a dated source naming her own workplace or separate work.",("imazu",)),
)


def build():
    index, army, _, _ = official()
    sources = [dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 360–362",
                    locator="Printed p. 223, closing case reviews"),
               dict(army, key=P+"army", access_date=DATE, locator="ASNEF.FIN.DAT; targeted page 223 eight-digit and padded seven-digit comparisons")]
    material = (
        ("ocs","https://www.armysignalocs.com/archived/ww2/42_09.html","World War II Signal OCS, Class 42-09",
         "Army Signal Corps OCS Association","Army Signal Corps OCS Association",None,"Alphabetical roster, Martin T. Huysman",B),
        ("hyams","https://www.worldradiohistory.com/Archive-Radio-Annual/1956/1001-1100-RA-1956.pdf","Radio Annual and Television Yearbook, 1956",
         "Radio Daily","Radio Daily / World Radio History","1956","Television film executives listing; Jerome S. Hyams, postwar only",C),
        ("mis","https://java-us.org/wp-content/uploads/2023/09/7.pdf","Military Intelligence Service (MIS) Registry Merged (alphabetical)",
         "Japanese American Veterans Association","Japanese American Veterans Association",None,"Physical pp. 50, 52; entries 2499 and 2595",B),
        ("hyunbook","https://uhpress.hawaii.edu/title/in-the-new-world-the-making-of-a-korean-american/","In the New World: The Making of a Korean American",
         "Peter Hyun; publisher's description","University of Hawaiʻi Press","1995","Description of the 1930 Civic Repertory Theatre stage role",B),
        ("hyuntimes","https://www.latimes.com/archives/la-xpm-1993-09-04-mn-31536-story.html","Peter Hyun; Director and Author Chronicled Korean-Americans",
         "Los Angeles Times","Los Angeles Times","1993-09-04","Obituary; prewar Federal Theater and wartime Army roles",C),
        ("icardimemo","https://www.cia.gov/readingroom/docs/CIA-RDP62-00631R000200030050-3.pdf","Memorandum on the Holohan Case",
         "U.S. government memorandum","CIA Reading Room",None,"Opening page; identifies Lt. Aldo Icardi and law study before entering service",A),
        ("icarditime","https://time.com/archive/6617540/armed-forces-the-case-of-the-missing-major/","Armed Forces: The Case of the Missing Major",
         "TIME","TIME","1951","Paragraphs describing Icardi's University of Pittsburgh law studies and postwar completion",C),
        ("icardiobit","https://www.legacy.com/us/obituaries/orlandosentinel/name/aldo-icardi-obituary?id=6689108","Aldo Lorenzo Icardi obituary",
         "Orlando Sentinel","Orlando Sentinel / Legacy","2011","Opening biography; full name, Pittsburgh studies and OSS affiliation",C),
        ("iglehart","https://paw.princeton.edu/memorial/iredell-w-iglehart-49","Iredell W. Iglehart ’49",
         "Princeton Alumni Weekly","Princeton Alumni Weekly",None,"Opening memorial paragraphs, Kent School and prior Army service",B),
        ("imazeki42","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2302_Jun_11_1942.pdf","Pacific Citizen, June 11, 1942",
         "Pacific Citizen","Pacific Citizen","1942-06-11","Walerga Wasp publisher identified in report quoting Sacramento Bee letter",C),
        ("imazeki46","https://www.pacificcitizen.org/1946/11/plans-for-1947-jacl-action-on-citizenship-and-evacuation-claims/","Howard Imazeki Gets Civil Service Post in Japan",
         "Pacific Citizen staff","Pacific Citizen","1946-11-30","Vol. 23, no. 21, p. 1; postwar editorial position and wartime OWI employment without dates",C),
        ("imazu","https://encyclopedia.densho.org/Eddie_Y._Imazu/","Eddie Y. Imazu",
         "Densho Encyclopedia","Densho Encyclopedia",None,"Biographical paragraph noting Aiko's art, not a named employer",B),
    )
    sources.extend(dict(source(P+k,u,t,c,h,d,l,q),access_date=DATE) for k,u,t,c,h,d,l,q in material)
    updates, attempts = [], []
    for row,box,pid,identity,status,query,notes,step,refs in CASES:
        action = f"Review Box {box}. {step}"
        updates.append(dict(
            person_id=pid, identity_status=identity, identity_evidence=notes, research_status=status,
            manual_review_required=True, next_action=action, archival_review_priority="medium" if pid==ICARDI else "high",
            **({"name_variants":["Aldo Lorenzo Icardi"]} if pid==ICARDI else {}),
        ))
        attempts.append(dict(
            key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review", attempt_number=1,
            started_at=DATE+"T03:50:00-05:00", completed_at=DATE+"T04:00:00-05:00",
            query_text=f"Printed p. 223/{row}: {query}.", query_variant_type="page223_individual_case_review",
            outcome="source_reviewed" if refs else "no_result", sources_reviewed=1+len(refs),
            candidate_sources_rejected=int(status==F), research_notes=notes+(" Sources: "+", ".join(P+x for x in refs) if refs else ""),
            rejection_reasons=notes, next_action=action, research_agent_version=P+"v1",
        ))
    org = organization(P+"pitt","University of Pittsburgh","university",organization_id="5122f792-21b7-5a1f-9aee-db92c58f1dc7",
                       city="Pittsburgh",state_or_region="Pennsylvania",
                       normalization_notes="The contemporary sources use Pitt and University of Pittsburgh. Student and dental-fraternity status are not counted as employment.")
    timing = ("The declassified memorandum explicitly dates the study before military service; TIME names the school and puts "
              "completion after the war. School enrollment is not employment, and no academic term or immediate predecessor is claimed.")
    aff = dict(key=P+"law-study",person_id=ICARDI,organization_key=org["key"],organization_name_as_found="University of Pittsburgh",
               relationship_type="student",role_title="Law student",city="Pittsburgh",state_or_region="Pennsylvania",country="United States",
               date_precision="Before military service; original enrollment and return dates not established",
               pre_oss_temporal_basis="documented_prewar",identity_confidence=H,claim_confidence="high",source_quality=A,publication_status="published",
               research_notes=timing)
    claim = dict(key=P+"law-claim",person_id=ICARDI,affiliation_key=aff["key"],claim_type="other_pre_oss_affiliation",
                 claim_text="Aldo Icardi studied law at the University of Pittsburgh before entering military service.",
                 evidence_paraphrase="A declassified government memorandum identifies him as a Pittsburgh law student before entering service; TIME names the University of Pittsburgh and dates completion to after the war.",
                 identity_match_assessment=ICARDI_MATCH,temporal_assessment=timing,match_notes=ICARDI_MATCH,claim_confidence="high",
                 source_quality=A,publication_status="published",
                 sources=[dict(source_key=P+x,support_type="context_only" if x in {"index","icardiobit"} else "supports")
                          for x in ("icardimemo","icarditime","icardiobit","index")])
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 223 closing reviewer",sources=sources,organizations=[org],
                affiliations=[aff],claims=[claim],person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
