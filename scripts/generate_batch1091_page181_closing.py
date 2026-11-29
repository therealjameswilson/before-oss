"""Reproduce the 34 closing page 181 dispositions and reviewed Army decisions."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1091-p181-close-"
REVIEWER = "Before OSS page 181 closing reviewer"
OUTPUT = ROOT / "research/evidence-page181-gregory-through-griffin-closing_batch-1091_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1091_closing.csv"
GRELECKI = "4c0d9525-9727-5872-99f7-d4518b9418ea"
GREUZARD = "e1c4e3ff-b542-5d7c-905b-4a4b139e7371"
GRETES = "2f760ac1-6ea2-569a-be2b-b516cd0b2216"
GRIDER = "cc79e4cd-ff0a-5f3a-87d8-584f58b0ec3c"
GRIESDON = "5b918eb5-0b2f-59dd-9423-c576acd8abe4"
SHARED = ("The same protected identifier is printed under Charles F. Grider (Box 293) and Charles F. Crider (Box 153). "
          "The Army file agrees with the Crider spelling. The shared field cannot establish that the filings are identical, or that the Army occupation belongs to the Grider entry.")
GRIESDON_MATCH = ("The Army rendering GRIESDORN and the printed Griesdon differ by a single inserted r near the end of the surname. "
                  "Edwin J. and the remaining letters agree, and the concordant protected field is not shared by another indexed person. "
                  "This supports the specific Army-entry match; the rendering is retained as a variant, not a correction to the index.")

# The no-occupation codes are handled as identity evidence, not decoded as jobs.
ARMY = (
    (18, "86ac4138-d1f4-5882-868e-d317e4038372", "Walter Gress", "9caa9d4f-4a78-551c-9bae-32ed373757bd", "1943-07-22", "993", None, None, MATCH),
    (30, "d2c6f6f2-cb86-5a70-906f-449fcd128c24", "Carl B. Grider", "268b9777-b8f2-5a6f-a1e8-a4572f4dda64", "1943-03-12", "999", None, None, MATCH),
    (31, GRIDER, "Charles F. Grider", "41e50ee4-cfa4-54ce-b11e-640fc01788a9", "1942-09-07", "306", None, None, SHARED),
    (33, "576b1142-26d2-5e61-bac8-dde6c3378b43", "Stephen F. Griegal", "65df7a57-f136-5c98-b630-4d9e9aefdee8", "1940-11-29", "736", 174, "chauffeur or driver (bus, taxi, truck, or tractor category)", MATCH),
    (35, GRIESDON, "Edwin J. Griesdon", "e69e6545-ced0-50fa-b2d0-865fb897b48a", "1943-08-17", "736", 174, "chauffeur or driver (bus, taxi, truck, or tractor category)", GRIESDON_MATCH),
    (41, "4a43abbf-af6f-54ed-8158-b2f5ca2a7f7d", "Joseph A. Griffin", "6f1ed105-304d-56c9-a278-cbf88092b1c0", "1941-07-30", "170", 171, "sales clerk", MATCH),
    (42, "7ff559e4-2578-5f85-9f11-634521d6128e", "Norman M. Griffin", "8e3cc0a5-c334-5d88-93a9-6da722e8bb77", "1942-12-08", "478", 174, "machine shop and related occupations, not elsewhere classified", MATCH),
    (44, "e612befd-2067-5102-963a-c853653c97d3", "Peter T. Griffin", "dc16b9af-a37b-5b4f-9370-ca4f3e1eb4e2", "1941-02-24", "999", None, None, MATCH),
    (45, "9ece69db-450e-5b69-9284-a25e6e59db10", "R. W. Griffin", "9cfab819-4b71-5798-8f9a-16f5516307c2", "1943-02-18", "106", 171, "financial institution clerk, not elsewhere classified", MATCH),
)

# Each line is a reviewed filing. Counts exclude snippets and unopened leads.
CASES = """2|74d2998f-8565-5ee7-9c49-f6df2b8ae20d|Walter L. Gregory Jr.|292|1|identity|suffix and middle initial, wartime and directory searches|Same-name wartime and directory discoveries lack the suffix or the protected cross-reference. The indexed Jr. is not optional in resolving the filing.
4|00e117c5-1348-5826-b5dd-45ad023959d0|John Leroy Gregson III|292|1|archive|John Leroy Gregson with and without III, John L. Gregson, wartime and occupation sources|Genealogical discoveries do not tie the third of this name to OSS. The two given names and suffix remain as printed; no earlier work is assigned.
5|662007d2-ddcc-51e4-a62e-2fabc2e49cdc|Stephen F. Greigal|292|1|identity|Greigal and Griegal, Army and earlier work|The page separately prints Greigal and Griegal. Only the Griegal filing matches the Army entry's nonshared protected field. Retain both and withhold the Army occupation from this filing.
9|7862b436-6d3a-5612-9c22-237cf29d507c|Norman A. Gremel|292|2|archive|Norman A. Gremel and Norman Gremel, wartime service, education and work|The opened namesake memorial does not establish an OSS bridge or wartime work. A medical title from a later source is not an earlier occupation.
11|67310b55-53cd-5ca2-b9dc-0956e7439450|Joseph A. Grenci|292|1|identity|Joseph A. and Joseph Grenci, wartime rosters and earlier work|The separate Joseph L. Grenci filing and other community service entries do not identify this Joseph A. No earlier occupation is imported from the same surname or another initial.
14|7d47e497-e05b-5acd-9b1f-f84e7c0d9ee5|Bernardine A. Greno|292|1|archive|Bernardine and Bernardine A. Greno, period work, OSS and directory searches|No period source ties the printed given name and initial to an employer or earlier institutional role. Surname-only directory results are not used.
15|9a2cdeec-5fc2-5995-8386-5b054e626394|Dale H. Grenseman|292|2|archive|Dale H. and Dale Henry Grenseman, military and period trade employment|The opened federal name index gives later Dale Henry entries. A 1956 engineering directory lead is a later observation even if the names prove concordant; no earlier broadcasting work, employer, or branch is inferred.
17|3896ef84-02b1-56f3-8ef5-96af0cfb31f3|Orpha J. Gresham|293|1|archive|Orpha J. Gresham and Orpha Gresham, WAC and WAAC terms, earlier work|The page prints Sgt./WA. Search returns where Gresham is a place rather than a surname do not identify her. The rank notation does not establish civilian work or a preceding unit.
21|1ffd43d9-97d4-528a-a372-b6737034d1eb|Alvin G. Greudenburg|293|1|archive|Greudenburg, Greudenberg and Grudenburg, Army and OSS captain, previous employment|No independent earlier posting or employment links to this captain. The variant spellings remain search terms rather than adopted names; the index does not by itself establish a branch.
24|fb96d855-16f3-5277-a89c-3da3c329b7ae|Charles Grey|293|2|identity|Charles Grey, Charles Gray variant discovery, wartime affiliation and earlier work|An aviation archive identifies C. G. Grey, not an independently matched Charles Grey in this index. Do not assign a British employer or nationality from the surname.
26|8ca028b1-8f80-58a1-beac-e8f9a3688f61|Joseph M. Grgat|293|1|archive|Joseph M. Grgat and Joseph Grgat, military and earlier occupation|A later service lead has the distinctive name but was not accessible in the military publication. No prior occupation or earlier rank is supported by an exact-name hit alone.
27|ace82356-aa3e-5e31-b257-c4b1fdbad7b7|William C. Gribben|293|1|identity|William C. Gribben, William Gribben, wartime naval and civilian work sources|Cemetery, service and same-surname records do not corroborate this C-initial name and protected field. Do not infer the service branch from the identifier format.
28|616c89f7-b9e2-553a-b740-03c2b7c1e825|Francis J. Gribble|293|1|identity|Francis J. Gribble, with and without Jr., wartime Army and earlier occupation|The Jr. lead is uncorroborated by a wartime source and suffix is absent from this entry. No Cape Cod affiliation or other namesake's profession is assigned.
29|e5759334-8f7b-50bc-b835-2cd24b954ccc|Michael C. Gribbon|293|1|identity|Michael C. Gribbon and Michael Gribbon, wartime records and earlier work|The sources discovered do not independently connect a middle-name expansion or later role to this wartime person. No occupation is carried over from an unlinked namesake.
32|5af2d30b-4f25-5f4a-b36c-97c7cac79105|Cecil J. Gridley|293|1|archive|Cecil J. and Cecil Gridley, Army or Navy wartime sources and work history|No checked source links the protected field, initial and prior job. Same-surname air and maritime discoveries do not establish this person's assignment.
34|bfe6c735-0bf5-5223-a68b-18f7f97677fd|Raymond Willi Griep|293|1|archive|Raymond Willi Griep and search expansions Raymond William and Raymond W., wartime and earlier workplaces|The original first-name field ends Willi. No source ties the expanded name or a particular prior employer to this filing; the indexed form remains unchanged.
36|0eebac1c-ccfc-5a24-a4cb-999ef17125ae|Elinor P. Griest|293|1|archive|Elinor P. Griest, Elinor and Eleanor variants, wartime civilian agencies, period directories and press|The found directory and publication leads do not identify the indexed initial and earlier role. The spelling Eleanor is only a discovery variant.
37|a4c16ad9-36cc-51ee-8260-b25c5df4ed5c|Arthur B. Griffin Jr.|293|1|identity|Arthur B. Griffin Jr., Arthur B. Griffin, major, wartime and employer queries|Common-name results lack corroboration on the middle initial, suffix and indexed grade. The printed Major does not identify an Army unit or a prior civilian employer.
38|a9b2754e-b56d-56a3-b228-05fbabf03c97|Charles R. Griffin|293|1|identity|Charles R. and Charles Griffin, military and period directory searches|Common-name results provide no independent protected crosswalk and dated earlier affiliation. Retain the R initial and keep the other Charles Griffin profiles separate.
39|8c3086d0-f473-5b5d-8a5d-42a54f1af128|Helen R. Griffin|293|1|identity|Helen R. and Helen Griffin, wartime government and earlier civilian work|The R-initial identity is not substantiated by the period or later namesake discoveries. A civic or military role is not inferred from a first and surname overlap.
43|d5bd7757-5a55-574f-8519-6baa23e492ba|Patricia A. Griffin|293|1|identity|Patricia A. and Patricia Griffin, wartime OSS, civilian placement and occupation queries|Modern personnel results and the uninitialed namesakes are not evidence of a wartime identity or employer.
46|212975a5-ab88-5393-85dc-0245f4d3b19e|Robert T. Griffin|294|1|identity|Robert T. and Robert Griffin, wartime rosters, period directories and prior occupation|The common surname, given name and other Robert Griffin filings do not identify this T-initial person. No occupation or unit is imported from a namesake."""

ATTEMPT_CONTEXT = {
    9: "Namesake memorial opened: https://www.langelands.com/obituaries/Norman-A-Gremel-MD?obId=38869284",
    15: "Later Federal name index: https://www.archives.gov/kansas-city/finding-aids/lincoln-naturalization.html",
    24: "Different aviation filing: https://raes.soutron.net/Portal/Default/en-GB/RecordView/Index/4190512",
    26: "Later official publication was not retrievable; treat it as unopened: https://www.armyupress.army.mil/Portals/7/combat-studies-institute/csi-books/lewis.pdf",
}


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 292–294",
                      locator="Printed PDF p. 181; see also printed p. 98 row 20 for a separate Crider filing",
                      rights_notes="Original spellings, grades and notes checked; protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 171 and 174")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "umd", "https://umterps.com/documents/download/2023/7/11/MLAX_Record_Book_Thru2023-2.pdf#page=38",
               "University of Maryland Men's Lacrosse Record Book through 2023", "Maryland Athletics",
               "University of Maryland", "2023", "Physical pp. 26 and 38; 1941 record and 1942 All-America named entries", B),
        source(P + "usila", "https://static.usila.org/custompages/North_South_Rosters/NS-Rosters-Year.pdf#page=2",
               "North–South All-Star Game Rosters by Year", "United States Intercollegiate Lacrosse Association",
               "United States Intercollegiate Lacrosse Association", None, "Physical p. 2; 1942 South roster, Ray Grelecki, Maryland", B),
        source(P + "hcm", "https://baotanghochiminh.vn/bien-nien-tieu-su/p-628.htm",
               "Biographical chronology: 1 September 1945 entry", "Hồ Chí Minh Museum",
               "Hồ Chí Minh Museum", None, "1 September 1945, entry naming Grélecki with Patti; identity context only", B),
        source(P + "oregon", "https://oregonnews.uoregon.edu/lccn/sn85042472/1942-07-17/ed-1/seq-8.pdf",
               "Athletes Top Ranks In Army Officers’ School", None, "The Register-Guard; Historic Oregon Newspapers, University of Oregon",
               "1942-07-17", "Edition 1, image 8, printed page eight; original small column verified visually",
               "C_reputable_contemporary_or_scholarly"),
        source(P + "hopkins", "https://jscholarship.library.jhu.edu/bitstreams/ba33d82b-13b4-4166-9976-661d1c9799a6/download#page=1",
               "Candidates for Degrees, June 2, 1942", "The Johns Hopkins University", "Sheridan Libraries, Johns Hopkins University",
               "1942-06-02", "Commencement 1941–1960 digital program, physical p. 1; Bachelors of Arts candidates", A),
        source(P + "bel", "https://bel-memorial.org/documents/Tableau_des_infiltrations_en_France_1940-1945_as_per_8-12-2023.pdf#page=190",
               "Historique des infiltrations en France, 1940–1945", None,
               "Belgian Memorial", "2023", "Physical p. 190; Greuzard-Burcat dossier pointer GR 28 P 4 175/169",
               "D_correlative_or_secondary"),
    ))
    organizations = [
        organization("umd", "University of Maryland", "university", organization_id="57b220a8-e7c0-53d8-8565-a287d3bc6bd7",
                     city="College Park", state_or_region="Maryland", normalization_notes="Student and clerical relationships are modeled separately."),
        organization("rotc", "University of Maryland Reserve Officers’ Training Corps", "campus military training program",
                     aliases=["Maryland ROTC"], city="College Park", state_or_region="Maryland",
                     normalization_notes="University campus cadet training; a cadet grade is not an active-duty military commission or paid employment."),
        dict(key="hopkins", canonical_name="Johns Hopkins University", historical_name="The Johns Hopkins University",
             organization_id="eaf88b32-6153-57ab-8918-940e56a54628", aliases=["Johns Hopkins"], organization_type="university",
             sector="academia_and_research", city="Baltimore", state_or_region="Maryland", country="United States",
             normalization_notes="Existing canonical organization reused."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator,
                    support_type="context_only" if context else "supports")

    def index(row, box=293):
        return ref("index", f"Printed PDF p. 181 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejected=None, **person_values):
        action = action or f"Review the Box {box} folder for protected identity, earlier jobs and a dated OSS appointment."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            manual_review_required=identity != "high_confidence" or status == "needs_temporal_review",
                            archival_review_priority="high", next_action=action, **person_values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 181/{row}: "{name}"; {query}.',
                             query_variant_type="institutional_period_archive_earlier_work_review", attempt_number=1,
                             started_at=DATE + "T08:51:00-05:00", completed_at=DATE + "T09:01:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejected)),
                             rejection_reasons=rejected, research_notes=note, next_action=action,
                             research_agent_version="before-oss-b1091-p181-close-v1"))

    def claim(key, pid, claim_type, statement, paraphrase, match, timing, citations, *, confidence="medium", quality=A,
              publication="publish_qualified", affiliation_key=None):
        claims.append(dict(key=P + key, person_id=pid, affiliation_key=affiliation_key, claim_type=claim_type,
                           claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=match,
                           temporal_assessment=timing, match_notes=match, source_quality=quality, claim_confidence=confidence,
                           publication_status=publication, sources=citations))

    for row, pid, name, _, date, code, page, role, match in ARMY:
        army_ref = ref("army", f"Army entry {date}; protected identity field withheld")
        civil_query = "exact indexed name, wartime records and earlier work sources; private Army-entry comparison"
        if pid == GRIDER:
            claim(f"identity-{row}", pid, "identity", "The identical protected field appears on two differently spelled index filings.",
                  SHARED, match, "The wartime date pertains to the Army entry, not a verified occupation for this filing.",
                  [army_ref, ref("index", "Printed PDF p. 181 row 31, Box 293; p. 98 row 20, Box 153", context=True)],
                  confidence="conflicting", publication="conflicting")
            record(row, pid, name, 293, "conflicting_sources", "conflicting", match, civil_query, SHARED, 3,
                   action="Compare the original files in Boxes 153 and 293 before assigning the Army-entry occupation or merging the filings.")
            continue
        if role is None:
            record(row, pid, name, 293, "requires_archival_review", "high_confidence", match, civil_query,
                   f"The {date} record corroborates identity. Code {code} supplies no reliable specific job or employer for this profile.", 3)
            continue
        key = f"army-{row}"
        timing = "The Army-entry date records an observation, not the dates of civilian work or the OSS appointment."
        note = "The category does not provide a named employer, exact duties, or duration."
        if row == 33:
            note += " The separate Greigal filing is not linked to this Army observation."
        if row == 45:
            note += " Initials are retained; no named bank or business is assigned."
        affiliations.append(dict(key=P + key, person_id=pid, role_title=role, occupation=role,
                                 relationship_type="unknown", start_date=date, end_date=date,
                                 date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                 identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
                                 publication_status="publish_qualified", research_notes=timing))
        claim(key, pid, "occupation", f"The {date} Army entry records the civilian category: {role}.",
              f"Army occupation group {code}. {note}", match, timing,
              [army_ref, ref("code", f"Physical PDF p. {page}, group {code}"), ref("tech", context=True), index(row)],
              affiliation_key=P + key)
        record(row, pid, name, 293, "occupation_only_found", "high_confidence", match, civil_query, note, 4,
               **({"name_variants": ["Edwin J. Griesdorn"]} if pid == GRIESDON else {}))

    ramon_match = ("The printed unusual full name Ramon Grelecki matches the 1942 Maryland Athletics record exactly. "
                   "The same athletics archive and USILA use Ray Grelecki; the Hồ Chí Minh Museum independently names Grélecki in the 1945 Patti chronology. "
                   "These corroborate an athletic identity and wartime context; they do not equate unverified Marine roster numbers or give a branch transfer.")
    timing = ("The 1941 athletics observation predates OSS. Collegiate athletics and contemporaneous campus ROTC support student status, not an enrollment interval, degree, pay or OSS appointment date.")
    affiliations.append(dict(key=P + "maryland", person_id=GRELECKI, organization_key="umd", organization_name_as_found="Maryland",
                             role_title="student and collegiate lacrosse player", relationship_type="student", city="College Park",
                             state_or_region="Maryland", country="United States", date_precision="1941 and 1942 season observations only",
                             pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence", claim_confidence="high",
                             publication_status="published", source_quality=B, research_notes=timing))
    claim("maryland", GRELECKI, "other_pre_oss_affiliation", "University of Maryland records place Ramon Grelecki in collegiate lacrosse in 1941 and 1942.",
          "Maryland records a 1941 Ray Grelecki observation and a 1942 Ramon Grelecki All-America entry. USILA separately lists Ray Grelecki for Maryland in 1942.",
          ramon_match, timing, [ref("umd"), ref("usila"), ref("oregon"), ref("hcm", context=True), index(6, 292)], confidence="high", quality=B,
          publication="published", affiliation_key=P + "maryland")
    rotc_timing = "The July 1942 news item dates the campus training observation, not the beginning of training or an intervening Army-to-OSS transfer."
    affiliations.append(dict(key=P + "rotc", person_id=GRELECKI, organization_key="rotc",
                             organization_name_as_found="Reserve Officers Training Corps at Maryland",
                             role_title="cadet lieutenant colonel", relationship_type="student", city="College Park", state_or_region="Maryland",
                             country="United States", date_precision="July 1942 newspaper observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                             identity_confidence="high_confidence", claim_confidence="medium", publication_status="publish_qualified",
                             source_quality="C_reputable_contemporary_or_scholarly", research_notes=rotc_timing))
    claim("rotc", GRELECKI, "other_pre_oss_affiliation", "A July 1942 newspaper places Grelecki in Maryland's campus ROTC, at cadet lieutenant colonel grade.",
          "The article names Ray Grelecki with other student athletes serving in the campus training corps. The cadet grade is not an active-duty Army rank.",
          ramon_match, rotc_timing, [ref("oregon"), ref("umd", context=True), index(6, 292)],
          quality="C_reputable_contemporary_or_scholarly", affiliation_key=P + "rotc")
    record(6, GRELECKI, "Ramon Grelecki", 292, "needs_temporal_review", "high_confidence", ramon_match,
           "Ramon and Ray Grelecki; wartime OSS, Marine rosters, athletics records and yearbook discovery",
           "Athletics and campus ROTC support student status. No paid employer, formal enrollment interval, degree, immediate military predecessor or active-duty commission is asserted.", 6,
           action="Compare Box 292 with an original enrollment or yearbook record and dated military or OSS orders. Verify any Marine roster bridge independently.",
           rejected="The museum's Marine roster entry did not independently corroborate the protected identifier and gave no usable assignment chronology.",
           name_variants=["Ray Grelecki"])

    gretes_match = ("The university program and the index have the same distinctive full name and middle initial. The program says Virginia, "
                    "but the index does not give a matching place to corroborate this, and no service or personnel-file bridge was opened.")
    gretes_timing = "The commencement program is dated June 2, 1942, before OSS was established. The program gives no enrollment interval, degree confirmation, or COI/OSS entry date."
    affiliations.append(dict(key=P + "hopkins", person_id=GRETES, organization_key="hopkins",
                             organization_name_as_found="The Johns Hopkins University", role_title="Bachelor of Arts degree candidate",
                             relationship_type="student", date_precision="June 2, 1942 commencement listing only", pre_oss_temporal_basis="documented_prewar",
                             identity_confidence="probable", claim_confidence="medium", publication_status="publish_qualified",
                             source_quality=A, research_notes=gretes_timing))
    claim("hopkins", GRETES, "other_pre_oss_affiliation", "A likely match is listed as a Bachelor of Arts candidate at Johns Hopkins on June 2, 1942.",
          "The dated candidates list names Alexander J. Gretes of Virginia. It does not attest that the degree was awarded or that he worked for the university.",
          gretes_match, gretes_timing, [ref("hopkins"), index(20)], affiliation_key=P + "hopkins")
    record(20, GRETES, "Alexander J. Gretes", 293, "needs_identity_review", "probable", gretes_match,
           "exact and initial variants, wartime service, earlier work, and Johns Hopkins commencement records",
           "Retain the institution as qualified student evidence only. No employer or degree is asserted.", 2,
           action="Compare Box 293 with an original Johns Hopkins registrar or archival record to confirm the candidate's identity and date any wartime appointment.")

    french_match = ("The indexed French sous-lieutenant is filed under a possibly truncated compound surname. "
                    "The Belgian compilation gives a closely matching compound form and an SHD dossier pointer, "
                    "but the French authority's original listing and underlying file could not be independently opened.")
    claim("french-lead", GREUZARD, "identity", "A French archival dossier may correspond to the truncated Greuzard-Burc entry.",
          "The compilation refers to Greuzard-Burcat and cites SHD GR 28 P 4 175/169. The original spelling and identity crosswalk need checking.",
          french_match, "An index and compilation do not identify any earlier occupation or establish the OSS appointment date.",
          [ref("bel"), index(22)], confidence="low", quality="D_correlative_or_secondary", publication="withheld_low_confidence")
    record(22, GREUZARD, "Jean Greuzard-Burc", 293, "needs_identity_review", "probable", french_match,
           "Greuzard-Burc, Greuzard-Burca, Greuzard-Burcat and Greuzard; French resistance dossiers and wartime earlier employment",
           "Do not adopt a fuller spelling, an alternative biography, or a prior French assignment from the compilation alone.", 2,
           action="Compare Box 293 with the original SHD GR 28 P 4 175/169 dossier, including names, date, and former occupation.")

    for case in CASES.splitlines():
        row, pid, name, box, count, kind, query, note = case.split("|", 7)
        status = {"archive": "requires_archival_review", "identity": "needs_identity_review", "temporal": "needs_temporal_review"}[kind]
        record(int(row), pid, name, int(box), status, "unresolved", "The available records do not independently establish an earlier position for this indexed person.",
               query, " ".join(filter(None, (note, ATTEMPT_CONTEXT.get(int(row))))), int(count), rejected=note if int(row) in {9, 15, 24} else None)

    return dict(bundle_version="batch-1091-p181-close-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "conflicting" if pid == GRIDER else "accepted", match, REVIEWER, 1)
                         for _, pid, _, candidate, _, _, _, _, match in ARMY)
