"""Close first dispositions on page 196 while preserving the identity holds."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1106_page196_opening import C, D, JAMES_BLANK, JAMES_CIVILIAN

P = "b1106-p196-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page196-z-closing_batch-1106_2026-11-29.json"
RICHARD = "ee776895-8578-5b58-8d7a-750f26963365"

# A = needs identity review; U = unresolved pending archival examination.
# Search aliases below are not corrections or confirmed name variants.
ROWS = """3|51d07f8b-bb81-5bb1-91d1-f961e3bb60f4|Ralph Leighto Harrison|A|Printed Leighto, Ralph L. and Leighton; Army full-file name and short-field comparison, period service and civilian leads|The printed name is Ralph Leighto and the rank is T/5. One like-named Ralph L. Army record has a different protected field. No filing establishes Leighton as a correction, an earlier occupation, or a date of transfer.|army|Confirm the full indexed name and number in Box 316; compare earlier Army orders and civilian documentation.
7|df19cef2-bc35-5274-96fc-e6dbbe19c59d|Thelma M. Harrison|A|Exact initial, no-initial variant, wartime auxiliary and period civilian discovery, Army name check|The inspected Army bulk name comparison did not corroborate the middle initial; without an identifying grade or number, the nearby or similar Thelma entries are not attributable. No named pre-OSS work was established.|army|Check Box 316 for a birthplace or wartime branch before selecting any namesake.
8|c030934f-9d6e-5dae-ab6a-6c467b915df4|Thomas Mae Harrison|A|Printed Thomas Mae, Thomas M. and May search-only variant; Army file, official and period name discovery|The rendered first-name cell reads Thomas Mae. The Army file offers several Thomas M. entries, but a shared initial is not a link to the full printed name. No alternate spelling, branch, or job is inferred.|army|Compare Box 316 with a full-name service or civilian record; preserve Mae as printed.
9|3dddff20-4381-5c42-85a5-aeee029b10df|Verna Harrison|A|Uninitialed name and surname-first variant in Army, official OSS, and period institutional and newspaper discovery|Contemporary results concern different biographies and do not link a work or student record to the ungraded OSS filing. The Army comparison was also not a basis for identification.|army|Look for a full-name or dated identifier in Box 316 before attaching education or employment.
11|40e47078-c0b2-57a2-abb8-d6067da31aa7|William Dan Harrison|A|Printed full name, William D. and suffix variants; neighboring index filings, Army name check and period vocational sources|William Dan is printed separately from William Donov. Multiple Army William D. records and the shared initial do not identify either filing. No employer is assigned and neither given name is expanded.|army|Pull both Box 316 folders; look for separate wartime identifiers before attaching a civilian record.
12|11d3bb29-f208-5d9d-8455-11e668201e89|William Donov Harrison|A|Printed Donov, William D. and Donovan as a search alias; wartime and period job sources|The rendered first-name cell ends at Donov. Search hits about OSS director William Donovan do not match the surname Harrison. Army William D. names cannot resolve the two adjoining filings.|army|Check the Box 316 folder for the full name and date of assignment; do not equate the Dan and Donov entries.
16|b36c1d0b-af5f-5dc3-a45a-9e164c060735|Calvin E. Hart|A|Exact initial and uninitialed variants; wartime Army name check and earlier vocational searches|Army entries under Calvin Hart do not establish the middle initial and another identifier for this filing. Rank and protected field are blank. Neither an earlier occupation nor an assignment can be attributed.|army|Use Box 317 to establish a full name and corroborating location or unit.
17|e2d49bf3-4748-5744-9280-c9a9a2d9db54|Charles C. Hart|A|Exact C, uninitialed forms, Charles Calmer as a lead, State Department, Army and wartime occupation discovery|The State Department identifies a Charles Calmer Hart and dates his diplomatic appointments, but neither that chronology nor same-initial Army entries connect the diplomat to this ungraded filing. His government career is not attributed.|state,army|Verify the full first and middle names in Box 317 before linking a specific Charles Hart biography.
19|109b125d-68d3-5c92-86ee-cb2f54de726f|Donald R. Hart|A|Exact R, no-initial and surname-first variants; short-field comparison, Army and earlier occupation discovery|The protected field is too short for the exact crosswalk and exploratory padding did not hit. Several Army records have the same initials but no matching protected field. No branch, work, or entry date is attributed.|army|Read Box 317 for an unambiguous identifier and compare the appropriate branch records.
20|bcf80e85-d890-5261-833d-a68d9c43462d|G. B. Hart|U|G B with and without punctuation, Hart surname-first initials; wartime service and occupation search, short-field comparison|Neither the printed initials nor the negative exploratory Army padding check establishes a name expansion or branch. No independent employer or military role is attributable.|army|Request Box 317 for the complete name and dated service or earlier civilian evidence.
22|599a8310-a060-5434-908d-45ebd9e46f14|James H. Hart|A|Exact initial with captain, candidate full-name variants, 1945 Army Register and earlier military and civilian research|The Bataan account concerns a James Howard Hart identified as a second lieutenant; it does not connect him to this captain filing. The available register and period comparisons do not establish two corroborating identifiers. The indexed grade is retained without assigning a branch.|bataan,register|Inspect the captain's Box 317 folder for service branch, commission, and predecessor assignment.
28|85f03990-a453-5219-bfd3-3ce56e5b4fd1|Robert Clive Hart|A|Full Clive and Robert C. variants; short-field comparison, US and Allied official sources and period civilian discovery|The full printed middle name is Clive. Similar Robert C. military records do not independently reproduce it or agree with the protected field. Short-field formatting does not establish a branch, and the padded Army comparison was negative.|army|Use Box 317 to identify the issuing service or civilian source before matching the protected field.
30|5bf6cd73-3a9f-5d0d-a772-2b0f3acfb18e|Irene A. Hartl|U|Exact initial, surname-first and no-initial variations; wartime name comparisons and early newspaper and directory discovery|The reviewed discovery did not tie a matching initial to an independent wartime or occupational record. Later or differently spelled names cannot establish an earlier role or nationality.|army|Check Box 317 for a spelling variant, geographic identifier and pre-OSS documents.
32|c60d1b09-0b1e-5351-9918-c50ed7d74c1e|Eugene L. Hartlein|A|Exact name, Eugene Leo variant, Loyola records, Army file, and 1958 official nomination notice|The official 1958 notice prints the same name and a compatible protected suffix. That is later and not an OSS appointment. The January 1942 Army namesake has a different protected field. The Loyola yearbook names Eugene Leo Hartlein in 1938; its student record remains a lead until independently bridged to this filing. No training or teaching employer is inferred.|congress,loyola,loyola-news,army|Inspect Box 317 and the cross-service records to connect the Loyola student, earlier wartime record and later nomination.
34|87277aac-e069-5983-9d0e-f2c40cbf3ed7|Betty Eldridge Hartman|A|Full Eldridge and Betty E. variants, surname-first, official Army and wartime period employment discovery|A Betty E. Hartman Army entry is dated April 1946 and does not expand the initial or link the full indexed name. It cannot document a pre-OSS employer. Other biographical text did not independently establish this filing.|army|Consult Box 317 for an independently verified exact name and wartime chronology.
38|23749111-78d2-5fc5-a365-287676a96570|Edgar M. Hartman|A|Exact M, surname-first and Jr. variants; 1942 Army namesake, protected field and occupation-oriented discovery|The December 1942 Army entry gives Edgar M. Hartman Jr. and a different protected number, while the OSS line has no suffix. This comparison cannot supply an earlier occupation for the index filing.|army|Compare Box 317 with original service records and verify whether the suffix or short field has been omitted.
39|0c4b7f9a-e74a-5c25-bd81-f8e0c972218a|Philip F. Hartman|A|Exact F, Philip/Phillip and Hartman/Hartmann search variants; the Army record and short-field comparison|An apparently exact name in a December 1941 Army record carries a different protected field. Agreement on the name and a pre-OSS date is not enough to attribute the work or branch.|army|Identify the branch from Box 317 and compare independently dated service and vocational records.
40|142179d5-c95d-5c5c-9915-5566ebd62868|William F. Hartman|A|Exact F, Hartman and Hartmann search variants, short-field and Army name comparison and period directories|Several William F. records appear in the Army file. The exploratory padded field did not match and the filing gives no rank. No particular assignment, trade or employer is attributable.|army|Request Box 317; require corroborating location, grade, or protected field before selecting a namesake.
43|aa9d6e00-658e-53c1-b0c4-fd04b614eff8|Edward W. Hartmeister|A|Exact surname, Edward W., Sgt. and similar spellings; Army name and wartime public source comparisons|The neighboring Edward W. Hartmann and Lt. Joel T. Hartmeister are distinct filings. Neither corroborates the sergeant's name and grade in a dated pre-OSS role.|army|Review the separate Box 317 folders for the Sergeant and the matching wartime unit.
45|f1956a06-2665-5565-ab23-5afc0bfb0675|D. E. Hartshorne|A|Initials with and without punctuation, surname-first, wartime namesake and Yale obituary comparison|Yale's obituary records OSS service for Douglas Roy Hartshorne, but Roy does not corroborate the printed middle initial E. The supplied initials, without another identifier, also cannot be joined to the adjacent E. Y. filing. The broker and government work described by Yale are not attributed here.|yale|Request the D. E. Hartshorne folder in Box 317 and check the first and middle names in an independent OSS record."""


def build():
    index, army, *_ = official()
    sources = [
        dict(index, key=P + "index", access_date=DATE, locator="Printed p. 196, Boxes 316–317",
             archival_identifier="RG 226, Entry A1-224, Boxes 316–317",
             rights_notes="Printed names and grades retained; comparison identifiers withheld."),
        dict(army, key=P + "army", access_date=DATE,
             locator="Verified fixed-width Army file; names and initials were compared privately and short numeric values checked without altering the index")
    ]

    def src(k, url, title, author, publisher, date, locator, quality=B, **extra):
        sources.append(dict(source(P + k, url, title, author, publisher, date, locator, quality), access_date=DATE, **extra))

    src("loc", "https://findingaids.loc.gov/exist_collections/ead3pdf/gmd/2015/gm015003.pdf", "Richard Edes Harrison collection",
        "Library of Congress, Geography and Map Division", "Library of Congress", None,
        "Biographical Note, printed p. 3: Fortune staff appointment, start of freelancing, and OSS consulting", B,
        archival_identifier="Library of Congress finding aid gm015003, collection LCCN 95684605")
    src("mcmaster", "https://geography.wisc.edu/geods/wp-content/uploads/sites/15/2017/04/13mcmaster.pdf",
        "A History of Twentieth-Century American Academic Cartography", "Robert McMaster and Susanna McMaster",
        "Cartography and Geographic Information Science, via University of Wisconsin–Madison geography", "2002",
        "Vol. 29, no. 3, Richard Edes Harrison, printed pp. 307–308; staff and freelance roles and OSS consulting", C)
    src("map", "https://www.loc.gov/exhibits/churchill/wc-sword.html", "The Sword for Freedom: Churchill and the Great Republic",
        "Library of Congress", "Library of Congress", None,
        "Harrison/Fortune map item as context for published cartography, not an employer or recruitment record")
    src("state", "https://history.state.gov/departmenthistory/people/hart-charles-calmer", "Charles Calmer Hart",
        "Office of the Historian", "U.S. Department of State", None,
        "Chief-of-mission positions, dates in Albania and Persia; identity comparison only", A)
    src("congress", "https://www.congress.gov/85/crecb/1958/01/13/GPO-CRECB-1958-pt1-4-1.pdf",
        "Congressional Record, Senate, January 1958", "United States Congress", "Government Printing Office, via Congress.gov",
        "1958-01", "Printed p. 323 (PDF p. 87), nomination list, private comparison only; not a wartime assignment", A)
    src("loyola", "https://ecommons.luc.edu/loyolan/15/", "The Loyolan, 1938", "Loyola University Chicago",
        "Loyola University Chicago Archives and Special Collections", "1938", "Printed p. 99, Eugene Leo Hartlein, senior listing")
    src("loyola-news", "https://upload.wikimedia.org/wikipedia/commons/4/40/Loyola_News_1938-03-01.pdf",
        "The Loyola News, March 1, 1938", "The Loyola News", "Loyola University Chicago, digitized issue",
        "1938-03-01", "Printed p. 7, Eugene Hartlein named as an Arts senior", C)
    src("register", "https://archive.org/details/officialarmyregi1945unit", "Official Army Register for 1945",
        "U.S. War Department", "Government Printing Office, via Internet Archive", "1945-01-01",
        "Surname and given-name comparison; catalog does not supply a branch or identifier for the index filing", A)
    src("bataan", "https://bataanproject.com/hart-2nd-lt-james-h/", "Hart, 2nd Lt. James H.",
        None, "Bataan Project", None, "Military grade and full name for the comparison only", D)
    src("yale", "https://doczz.net/doc/4300983/1949-1950-obituary-record-of-graduates-of-yale-university",
        "Obituary Record of Graduates of Yale University, 1949–1950", "Yale University",
        "Yale University (online transcription)", "1951", "Printed pp. 161–162, Douglas Roy Hartshorne; middle initial does not match")
    src("rail", "https://libraryarchives.metro.net/dpgtl/employeenews/PE_Mag_1944_Nov.pdf",
        "Pacific Electric Magazine, November 1944", "Alec Hartman (James David Hart notice)", "Pacific Electric Railway Company, Metro Library and Archive",
        "1944-11", "James D. Hart notice, employment dated November 15, 1928; not a link to either OSS filing", C)

    affiliations, claims, people, attempts = [], [], [], []
    organizations = [dict(key=P + "fortune", organization_id="84be7b81-cb63-5fef-bb56-6d8289d3126d",
                          canonical_name="Fortune magazine", historical_name="Fortune magazine", aliases=["Fortune"],
                          organization_type="magazine", sector="journalism_and_media", city="New York", state_or_region="New York",
                          country="United States",
                          normalization_notes="The magazine is retained as the role and institution named by the source. Concurrent roles at publications need not imply separate legal employers.")]

    def ref(key, locator=None, relation="context_only"):
        return dict(source_key=P + key, locator_override=locator, support_type=relation)

    def index_ref(row, box=None):
        return ref("index", f"Printed p. 196/{row}, Box {box or (316 if row <= 13 else 317)}")

    def attempt(row, pid, name, query, note, task, references, *, rejected=0, number=1):
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 196/{row}: "{name}". {query}.',
                             query_variant_type="page196_closing_chronology_and_identity", attempt_number=number,
                             started_at=DATE + "T16:06:00-05:00", completed_at=DATE + "T16:13:00-05:00", outcome="source_reviewed",
                             sources_reviewed=len(references), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=task, research_agent_version=VERSION))

    def hold(row, pid, note, public, references):
        claims.append(dict(key=P + f"comparison-{row}", person_id=pid, claim_type="identity", claim_text=public,
                           evidence_paraphrase=note, identity_match_assessment=public, match_notes=note,
                           temporal_assessment="The compared evidence does not establish this filing's earlier occupation or employer.",
                           source_quality=A if len(references) > 1 and any(r["source_key"] in {P + "army", P + "congress", P + "state"} for r in references) else B,
                           claim_confidence="low", publication_status="withheld_low_confidence", sources=references))

    reject = {3, 22, 34, 38, 39}
    for line in ROWS.splitlines():
        row, pid, name, state, query, finding, keys, task = line.split("|")
        row = int(row)
        public = ("A possible namesake or index variant remains unresolved; the reviewed records do not establish an earlier role."
                  if state == "A" else "The pre-OSS role has not been established; the archival personnel file may clarify the identity.")
        if row == 32:
            public = "A later federal record provides a matching lead, but earlier education and wartime work are not securely linked."
        people.append(dict(person_id=pid, identity_status="ambiguous" if state == "A" else "unresolved", identity_evidence=public,
                           research_status="needs_identity_review" if state == "A" else "requires_archival_review",
                           manual_review_required=True, archival_review_priority="high", next_action=task))
        references = [index_ref(row), *[ref(k) for k in keys.split(",")]]
        attempt(row, pid, name, query, finding, task, references, rejected=int(row in reject))
        hold(row, pid, finding, public, references)

    identity = ("The Library of Congress identifies the cartographer Richard Edes Harrison and explicitly records OSS consulting. "
                "Published scholarship corroborates both Fortune staff work and his later OSS affiliation. Same-initial Army records are not assigned.")
    timing = ("The Library of Congress chronology puts the hiring in 1935; McMaster and McMaster date the staff interval from 1936 to 1938. "
              "The sources agree he was on staff by 1936 and began freelancing in 1938. This is not the role immediately before OSS.")
    refs = [index_ref(5), ref("loc", relation="supports"), ref("mcmaster", relation="supports"), ref("map")]
    for key, role, typ, message, when, extra in (
        ("fortune-role", "Staff cartographer", "employment", "Richard Edes Harrison was a Fortune staff cartographer by 1936 and began freelancing in 1938.",
         timing, dict(organization_key=P + "fortune", organization_name_as_found="Fortune", employer_name_status="named",
                      start_date="1936", end_date="1938", date_precision="Years only; documented by 1936, hiring year differs between sources")),
        ("freelance", "Freelance cartographer", "self_employment", "Harrison began working as a freelance cartographer in 1938 and continued making maps for Fortune.",
         "Freelancing began before OSS was established. The finding aid gives the broad 1945–59 consultancy span across multiple institutions, not the exact OSS appointment or whether he was immediately recruited from freelance work.",
         dict(start_date="1938", date_precision="Year freelance work began; no documented end date")),
    ):
        affiliations.append(dict(key=P + key, person_id=RICHARD, role_title=role, occupation="Cartographer", relationship_type=typ,
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 source_quality=B, claim_confidence="high", publication_status="published",
                                 research_notes=when, **extra))
        claims.append(dict(key=P + key + "-claim", person_id=RICHARD, affiliation_key=P + key, claim_type="other_pre_oss_affiliation",
                           claim_text=message, evidence_paraphrase=message, identity_match_assessment=identity, match_notes=identity,
                           temporal_assessment=when, source_quality=B, claim_confidence="high", publication_status="published", sources=refs))
    task = "Read the Box 316 folder and the Library of Congress professional papers for the precise Fortune hiring date, paid staff status, and order of OSS and other consultancy work."
    people.append(dict(person_id=RICHARD, identity_status="high_confidence", identity_evidence=identity,
                       name_variants=["Richard Edes Harrison"], research_status="documented_prewar_employer_found",
                       manual_review_required=True, archival_review_priority="high", next_action=task))
    attempt(5, RICHARD, "Richard E. Harrison", "Initial and expanded name, named employer, period maps, Army namesake comparison and OSS consulting records",
            timing + " Later Fortune map publication does not extend the payroll role.", task, refs)

    for row, pid in ((23, JAMES_CIVILIAN), (24, JAMES_BLANK)):
        task = "Compare the two Box 317 folders with biographical work records; do not assign a civilian career until there is an independent match."
        note = ("The November 1944 Pacific Electric staff magazine identifies a James David Hart in the railway's workforce from 1928. "
                "It is a different civilian biography from the Berkeley instructor already considered; no reviewed evidence links either to this filing.")
        public = "A second same-name career record has been found and withheld; neither employer is linked to this filing."
        refs = [index_ref(row, 317), ref("rail")]
        attempt(row, pid, "James D. Hart", "Follow-up exact full-name and period employer publication comparison", note, task, refs, number=2)
        hold(row, pid, note, public, refs)
    return dict(bundle_version=VERSION, reviewer="Before OSS page 196 closing archival reviewer",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
