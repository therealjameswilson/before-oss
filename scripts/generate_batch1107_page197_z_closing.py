"""Complete page 197's first dispositions without closing unsolved identities."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1106_page196_opening import C, D
from scripts.generate_batch1107_page197_opening import DATE, HASKELL

P = "b1107-p197-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page197-z-closing_batch-1107_2026-11-29.json"
HASTINGS = "09c4a06c-5b44-5a4d-a153-dd598bacf8f5"
HATCHER = "19391177-fcbd-5eb6-85a1-da4899d811bc"

# A = a specific identity ambiguity; U = insufficient identifying evidence.
HOLDS = """1|8155e7e1-33b3-5e5b-965d-d40a588ed8fa|James Hartshorne|A|Hartshorne and Hartshorn variants, exact OSS, contemporary work and New Jersey newspaper discovery|A James Hartshorne appears in a 1935 Red Bank school-community list; the name has no wartime bridge. Another town record concerns a nineteenth-century adult. Neither identifies the ungraded Box 317 filing or a civilian employer.|redbank
2|e67bf091-813b-5129-9147-377e7042507b|Lois W. Hartshorne|A|Exact initial, expanded Wilde form, OSS, Society of Woman Geographers and art exhibition records|The Library of Congress and Smithsonian document the distinctive name Lois Wilde Hartshorne. Her earlier painting and a reported union presidency are reasonable leads, but no reviewed record explains what the OSS filing represents. Do not assign her another person's faculty appointment or infer paid work from exhibition.|swg,smithsonian,gallery
4|4c007b2b-e077-5988-b3b8-5902bbb4a0e0|Charles F. Hartsock|A|Charles F. and Charles Hartsock, wartime lieutenant and service variants, Library of Virginia discharge collections and vocational discovery|A 1946 qualification form for a different soldier names a Lieutenant Charles F. Hartsock as discharging officer. It does not include this staff officer's service field or link the earlier ungraded OSS filing. The form's listed civilian employer belongs to the soldier being discharged.|discharge
5|fe284721-2fc1-5950-9542-5c61ed590d22|Ellen A. Hartt|U|Ellen A. Hartt, Ellen Hartt and Hart search-only variants, wartime OSS and period work searches|The records surfaced under Hart and Hartt did not independently corroborate the middle initial and wartime filing. Preserve Hartt as printed and do not combine other Ellen Hart biographies.|
11|637b345c-f117-591f-852a-842b159d2b02|Hazel R. Harvest|U|Name with and without R, surname-first, wartime OSS, archive and earlier directory or newspaper discovery|Period word-coincidence results about harvest are unrelated. No corroborating work record establishes the earlier occupation of the indexed Hazel R. Harvest.|
13|61764b22-57bf-5c4f-bb26-8d077deb6f6c|Eileen F. Harvey|A|Exact F, no-initial and surname-first OSS discovery, period directory and occupation searches|The 1941 Chelmsford directory results do not supply an exact wartime Eileen F. Harvey with corroborating identifiers. Modern same-name listings are not evidence and were not followed.|chelmsford
14|2382816d-4c53-521a-a2e6-56e04a609954|Evelyn Harvey|A|Uninitialed exact name, surname-first, official OSS and period training or civilian employment discovery|The common name and blank grade provide no basis for choosing an employee or wartime reviewer profile. A different given name or middle initial cannot be supplied from search results.|
15|ab474cf4-7ead-54f4-8c16-3b57aa2e27b7|Hall Harvey|A|Given Hall and surname Harvey, reversed-order search-only variant, academic and wartime official records|The index clearly places Hall in the given-name column. A source identifies the differently ordered name Harvey Porter Hall as an analyst, not Hall Harvey. The Australian wartime Harvey Hall also has reversed name order. No job is borrowed from either.|hall-dictionary
16|2efd1f2b-e077-5e66-bb36-9bec80853346|John M. Harvey|A|Full M and no-initial variants, official OSS and period occupational and wartime records|This line has an M initial and no grade. Public same-name wartime results do not link it to the uninitialed John Harvey or the independently indexed John H. Harvey. None establishes an earlier employer.|
17|776901c6-2930-55e7-94f0-df46ce51e6f0|John Harvey|A|Uninitialed name, surname-first, OSS and archives, wartime diary and jobs discovery|The editor of a printed wartime diary supplies no contemporaneous OSS link. The index does not supply an initial or grade. Keep this record separate from both nearby J. Harvey filings.|diary
18|b5c7f123-533f-5888-9f40-ac63a6e78434|John H. Harvey|A|Exact H and John H Harvey, military grade and date variants, wartime occupations and register discovery|The short protected field does not establish service branch. Multiple same-name biographies do not link this specific H filing to another wartime or civilian record.|
20|c3df0604-623a-55e8-875f-ef14c3555f0f|Aubrey H. Harwood|A|Exact H and uninitialed variants, wartime official and occupation or directory discovery|The modern same-initial government record carries a suffix not printed here and is not a wartime occupation record. A branch cannot be inferred from the short field.|
23|dc32cf2b-0c67-5582-ad5d-0a99a9966d7e|Kermit N. Haseley|A|Exact N and no-initial variants, military archive and earlier employment searches|An exact-name veterans cemetery transcription is an identity lead, but it does not corroborate the index's protected field or name a prior work role. A seven-digit number is not eligible for the exact eight-digit archive match.|haseley
26|68c6c1e8-104b-503f-906c-8f64e0906ccc|Edwin C. Haseltine|A|Exact C and no-initial variants; Army records, 1943 institutional notice and Springfield legal work|A 1943 period publication names a same-initial lieutenant and a 1950 opinion names an attorney. They do not establish this filing's protected identifier, the relevant pre-OSS baseline, or a wartime law employer. The 1950 law record is not projected back.|kkg,edwin-law
27|4c2b582d-96c7-5306-a579-8e0ba19e3520|Marshall Haseltine|A|Exact name and William Marshall as a search-only variant, OSS context, Bavarian archival inventory and earlier occupations|The Bavarian inventory names Marshall Haseltine in a role after the occupation of Munich. The index supplies no second identifier. That role does not establish that the same person came to OSS from civilian work or from that assignment.|bavaria
31|2ce36a31-7564-5d52-8726-2a76bfb52e34|Joseph H. Haskell|A|Exact H, surname-first and uninitialed forms, contemporaneous directory, service and civilian occupations|A 1914 directory has the same name without linking it to this filing. The short field and name do not permit borrowing another Haskell's branch, job or credentials.|brookline
32|b36d2797-8927-578d-8044-b0125cb99ca4|Paulett H. Haskell|A|Printed Paulett, Paulette and Heger as search-only variants, wartime sources and period occupation discovery|Likely name variants are not enough to attribute a role. No independent wartime employment record names this person with an OSS connection; do not use a different Haskell's civilian or military career.|
33|2ac55efc-58d8-5f92-82ce-9d19ed114b22|Margaret R.D. Haskins|U|Exact two initials, punctuation and shortening variants, official OSS and period directory or work discovery|Some surname directories match other given names or initials. Neither an expansion of R.D. nor an employer is supported for this filing.|
34|42b65166-5329-57a0-be33-b91e33f78964|John E. Hasper|A|Exact E, no-initial and surname-first variants with military records and civilian occupations|Other Hasper service records do not establish John E. and another corroborating detail. The short protected field does not establish branch or earlier duties.|
35|677332cb-af8f-595c-b22a-01a1074a4234|Frank Hass|A|Exact name, surname-first, Frank A/C and Martin Frank as leads, wartime records and earlier work sources|The 1935 Congressional Record names Martin Frank Hass, but nothing bridges him to this ungraded filing. The surname alone is insufficient to use a Congressional appointment or Army staff finding aid as an employment record.|congress
38|ea6ad7c8-a943-586d-be13-bbaf1a830575|[fnu] Hastings|U|Surname only, literal note and archives variants, NARA Entry 214 and neighboring index comparison|The printed given-name placeholder and truncated note do not identify a person. Entry 214 names a different specific Hastings in a later State Department record; do not use it to fill the blank. The original folder may explain the note.|entry214
39|9b5048a4-bd75-5c3b-86f4-6e8e73a3b1a1|Hessie V. Hastings|U|Exact V, uninitialed, surname-first and Hester as a discovery variant; wartime OSS and period directories|The period results contain the two words in unrelated entries or different names and do not corroborate the initial or an employer. No spelling correction has been made.|
40|b8a67aa9-5cde-5405-b723-eb7032e4652c|Laura Fellows Hastings|U|Printed full form, Laura F., Laura Fellows and surname-first variants, archives and period occupations|The uncommon full indexed form did not lead to a reliable linked contemporary work record. Initial-only references cannot establish a match. No education or role is assumed.|
41|4e04f409-884c-57af-9835-3761d68ab12e|Leon V. Hastings|A|Exact V, uninitialed and surname-first, period civilian and wartime service or official discovery|The wartime name search did not corroborate the V initial and an additional identifier. Neither the adjacent Hastings filings nor unrelated record snippets identify an earlier job for this person.|"""


def build():
    index, *_ = official()
    sources = [dict(index, key=P + "index", access_date=DATE,
                    locator="Printed p. 197, Boxes 317–319", archival_identifier="RG 226, Entry A1-224, Boxes 317–319")]

    def src(k, url, title, author, publisher, date, locator, quality, **extra):
        sources.append(dict(source(P + k, url, title, author, publisher, date, locator, quality), access_date=DATE, **extra))

    src("redbank", "https://ecode360.com/LO1625/document/430552907.pdf", "Long Branch Daily Record, March 30, 1935",
        None, "Long Branch Daily Record", "1935-03-30", "Red Bank community list; only a namesake lead", C)
    src("swg", "https://findingaids.loc.gov/exist_collections/ead3pdf/mss/2005/ms005005.pdf", "Society of Woman Geographers Records",
        "Society of Woman Geographers", "Library of Congress", None, "Printed p. 14, Box I:14, Lois Wilde Hartshorne, 1942–1948", B)
    src("smithsonian", "https://www.aaa.si.edu/collections/erle-loran-papers-9167/series-6", "Erle Loran papers, Series 6",
        "Archives of American Art", "Smithsonian Institution", None, "Box 10, Folder 14, exhibition material names Lois Wilde Hartshorne", B)
    src("gallery", "https://www.cwamericanmodernism.com/post/lois-wilde-hartshorne-1902-1972", "Lois Wilde Hartshorne",
        None, "CW American Modernism", "2023-09-06", "About the Artist; reports paintings and union election, not OSS work", D)
    src("discharge", "https://fromthepage.com/lva/world-war-ii-separation-notices-army-iii/work-1149136-005-094",
        "Army Separation Qualification Record, item 1149136_005_094", "U.S. War Department", "Library of Virginia",
        "1946-04", "Sheet 2, discharging officer's name and grade; civilian entries refer to another person", A)
    src("chelmsford", "https://www.chelmhist.org/DirectoryFiles/1941_List_of_Men_and_Women.pdf", "1941 List of Men and Women",
        None, "Chelmsford Historical Society digital collections", "1941", "Surname comparison; does not establish this filing", C)
    src("hall-dictionary", "https://dokumen.pub/the-united-states-in-the-middle-east-a-historical-dictionary-0313253412-9780313253416.html",
        "The United States in the Middle East: A Historical Dictionary", "David Shavit", "Greenwood Press (digitized copy)", None,
        "Biographical entry for the differently ordered name Harvey Porter Hall", D)
    src("diary", "https://michaelharrison.org.uk/wp-content/uploads/2022/05/The-Kremlin-Letters-Stalins-Wartime-Correspondence-with-Churchill-and-Roosevelt-ed-David-Reynolds-Vladimir-Pechatnov.pdf",
        "The Kremlin Letters", "David Reynolds and Vladimir Pechatnov", "Yale University Press (digitized copy)", "2018",
        "Bibliography; John Harvey is named as editor of a 1978 book, not as an OSS employee", C)
    src("haseley", "https://www.interment.net/united-states/wisconsin/veterans-burials/records.php?page=936&sort=za",
        "Veterans buried in Wisconsin cemeteries", None, "Interment.net", None,
        "Kermit N. Haseley, namesake records for comparison only", D)
    src("kkg", "https://wiki.kkg.org/images/2/28/THE_KEY_VOL_60_NO_4_DEC_1943.pdf", "The Key, vol. 60 no. 4",
        None, "Kappa Kappa Gamma", "1943-12", "Phi Chapter notice, same-name Lieutenant Edwin C. Haseltine", C)
    src("edwin-law", "https://www.leagle.com/decision/195041791fsupp3261334", "Corthorn v. Cleghorn", "U.S. District Court, W.D. Missouri",
        "Federal Supplement, via Leagle", "1950", "91 F. Supp. 326; attorney listed, later than the OSS", A)
    src("bavaria", "https://www.academia.edu/144081733/Office_of_Military_Government_for_Bavaria",
        "Akten der Militärregierung von Bayern im Bayerischen Hauptstaatsarchiv", None, "Bavarian State Archives (digitized inventory)",
        None, "Printed pp. 230–231, reference 10/85-3/5-1; Marshall Haseltine in Munich", B)
    src("brookline", "https://upload.wikimedia.org/wikipedia/commons/3/3a/Brookline_directory_%28IA_brooklinedirecto1914unse%29.pdf",
        "Brookline Directory, 1914", None, "Brookline Directory (digitized copy)", "1914",
        "Printed p. 107; name comparison only", C)
    src("congress", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1935-pt12-v79/pdf/GPO-CRECB-1935-pt12-v79-7-1.pdf",
        "Congressional Record, 1935", "U.S. Congress", "Government Printing Office", "1935",
        "Printed p. 13133, different full name Martin Frank Hass", A)
    src("entry214", "https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-214.html", "RG 226 Entry 214 inventory",
        "National Archives and Records Administration", "National Archives and Records Administration", None,
        "Named State Department case as a comparison, not a match to the initial-less filing", A)
    src("school", "https://files.eric.ed.gov/fulltext/ED616487.pdf", "School Life: Staff Appointments", "U.S. Office of Education",
        "Federal Security Agency, via ERIC", "1948-03", "Vol. 30, no. 6, printed p. 18, Halene Hatcher appointment biography", A,
        archival_identifier="ERIC ED616487")
    src("peabody", "https://collections.library.vanderbilt.edu/repositories/2/resources/1038", "Voices of Peabody Oral History Collection",
        "Vanderbilt University Special Collections", "Vanderbilt University Libraries", None,
        "Collection scope; George Peabody College for Teachers remained distinct until the 1979 merger", B)
    src("afs", "https://the-afs-archive.org/people-in-afs/article/hastings-wendell-morse-2-0790", "Hastings, Wendell Morse",
        "Archives of the American Field Service and AFS Intercultural Programs", "The AFS Archive", None,
        "Individual volunteer roster, France 1940; names and service", B)
    src("crimson", "https://www.thecrimson.com/article/1940/3/25/harvard-men-to-drive-in-french/", "Harvard Men to Drive in French Ambulances",
        None, "The Harvard Crimson", "1940-03-25", "Names Wendell M. Hastings among uncompensated AFS drivers", C)
    src("ambulance-history", "https://www.researchgate.net/publication/408305605_Database_for_Volunteer_Ambulance_Units_in_the_Battle_of_France_1940",
        "Database for Volunteer Ambulance Units in the Battle of France 1940", None, "Author research database, via ResearchGate",
        "2026", "Entry 231, records ambulance service in 1940 and later OSS affiliation; not a direct transfer order", D)
    src("finance-1939", "https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/final-1939-edition-598431/content/fulltext/rmbd_1939final_10_investmentbankersassociation",
        "Rand McNally Bankers Directory, Final 1939 Edition", "Rand McNally", "FRASER, Federal Reserve Bank of St. Louis",
        "1939", "Stock Exchange Members, New York Stock Exchange officers", C)
    src("finance-1942", "https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/final-1942-edition-600420/content/fulltext/rmbd_1942final_11_investmentbankers",
        "Rand McNally Bankers Directory, Final 1942 Edition", "Rand McNally", "FRASER, Federal Reserve Bank of St. Louis",
        "1942", "Stock Exchange Members, New York Stock Exchange officers", C)
    src("finance-1946", "https://fraser.stlouisfed.org/title/commercial-financial-chronicle-1339/august-29-1946-554632/fulltext",
        "Commercial and Financial Chronicle, August 29, 1946", None, "Commercial and Financial Chronicle, via FRASER",
        "1946-08-29", "Report identifies Colonel John Haskell as New York Stock Exchange vice-president; identity context only", C)
    src("finance-bio", "https://dokumen.pub/roosevelts-lost-alliances-how-personal-politics-helped-start-the-cold-war-069112129x-9780691121291.html",
        "Roosevelt's Lost Alliances", "Frank Costigliola", "Princeton University Press (digitized copy)", "2012",
        "Narrative of December 1943–January 1944 talks; identifies the OSS officer and civilian Stock Exchange position", C)
    src("frus", "https://history.state.gov/historicaldocuments/frus1944v01/d340", "Harriman to the Secretary of State",
        "W. Averell Harriman", "U.S. Department of State, Office of the Historian", "1944-01-06",
        "Foreign Relations of the United States, 1944, General, Vol. I, doc. 340, printed p. 580", A)

    organizations = [
        dict(key=P + "peabody-org", canonical_name="George Peabody College for Teachers", historical_name="George Peabody College for Teachers",
             aliases=["Peabody College"], organization_type="teachers college", sector="academia_and_research", city="Nashville",
             state_or_region="Tennessee", country="United States",
             normalization_notes="The historical college was separate from Vanderbilt University until the 1979 merger."),
        dict(key=P + "afs-org", organization_id="393fb75c-520a-5a51-91d6-0df0f0983f58", canonical_name="American Field Service",
             historical_name="American Field Service", aliases=["AFS", "American Field Service ambulance corps"],
             organization_type="volunteer ambulance service", sector="labor_nonprofit_and_religion", country="United States",
             active_dates="1914-present; wartime ambulance service before later educational mission",
             normalization_notes="Paul Ullman's relationship is recorded as volunteering, not employment."),
        dict(key=P + "nyse-org", canonical_name="New York Stock Exchange", historical_name="New York Stock Exchange",
             aliases=["NYSE"], organization_type="securities exchange", sector="finance_and_banking", city="New York",
             state_or_region="New York", country="United States",
             normalization_notes="Exchange executive position is not proof of employment by a private member bank."),
    ]
    people, attempts, claims, affiliations = [], [], [], []

    def ref(k, loc=None, support="context_only"):
        return dict(source_key=P + k, locator_override=loc, support_type=support)

    def box(row):
        return 317 if row <= 3 else 318 if row <= 31 else 319

    def index_ref(row):
        return ref("index", f"Printed p. 197/{row}, Box {box(row)}")

    def saved(row, pid, name, status, identity, public, note, query, refs, task, *, number=1, rejected=0, **extra):
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=public, research_status=status,
                           manual_review_required=True, archival_review_priority="high", next_action=task, **extra))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 197/{row}: "{name}"; {query}.',
                             query_variant_type="page197_closing_archival_and_occupation", attempt_number=number,
                             started_at=DATE + "T16:37:00-05:00", completed_at=DATE + "T16:43:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=task,
                             research_agent_version=VERSION))

    for line in HOLDS.splitlines():
        row, pid, name, state, query, note, keys = line.split("|")
        row = int(row)
        refs = [index_ref(row), *[ref(k) for k in keys.split(",") if k]]
        status = "needs_identity_review" if state == "A" else "requires_archival_review"
        public = ("The reviewed records do not distinguish this filing from possible namesakes."
                  if state == "A" else "Online sources reviewed so far do not establish an earlier role for this index filing.")
        if row == 38:
            public = "The given name is not printed, and the index note is truncated. The original file may identify the person."
        if row == 2:
            public = "There is a distinctive matching name in art and geographical archives, but the nature of this OSS filing remains unverified."
        task = f"Review Box {box(row)} for an independent name identifier and dated records of any earlier work or assignment."
        if row in (16, 17, 18):
            task = "Compare the three separate Harvey Box 318 filings; require a matching service field, location, or dated official assignment before attaching a civilian biography."
        elif row == 2:
            task = "Compare the Box 317 folder with the Society of Woman Geographers correspondence in Box I:14 and locate the contemporary exhibit and labor records."
        elif row == 38:
            task = "Read the Box 319 folder and original index label to identify the given name and meaning of the incomplete note."
        saved(row, pid, name, status, "ambiguous" if state == "A" else "unresolved", public, note, query, refs, task,
              rejected=int(row in {1, 4, 15, 17, 35, 38}))
        if len(refs) > 1:
            claims.append(dict(key=P + f"held-{row}", person_id=pid, claim_type="identity", claim_text=public,
                               identity_match_assessment=public, evidence_paraphrase=public, match_notes=note,
                               temporal_assessment="No relevant prior affiliation is established.", source_quality=D,
                               claim_confidence="low", publication_status="withheld_low_confidence", sources=refs))

    def positive(row, pid, name, ident, identity, note, query, refs, task, status, org, role, relationship, date, end, precision,
                 place, basis, publication="published", quality=B, confidence="high", number=1, variants=None):
        saved(row, pid, name, status, ident, identity, note, query, refs, task, number=number,
              **({"name_variants": variants} if variants else {}))
        key = P + f"affiliation-{row}"
        city, region, country = place
        affiliations.append(dict(key=key, person_id=pid, organization_key=P + org, organization_name_as_found={
            "peabody-org": "Peabody College", "nyse-org": "New York Stock Exchange", "afs-org": "American Field Service"}[org],
                                 role_title=role, occupation=role, relationship_type=relationship, start_date=date, end_date=end,
                                 date_precision=precision, city=city, state_or_region=region, country=country,
                                 pre_oss_temporal_basis=basis, identity_confidence=ident, source_quality=quality,
                                 claim_confidence=confidence, publication_status=publication, research_notes=note,
                                 **({"employer_name_status": "named"} if relationship == "employment" else {})))
        claims.append(dict(key=key + "-claim", person_id=pid, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=note, evidence_paraphrase=note, temporal_assessment=precision, identity_match_assessment=identity,
                           match_notes=identity, source_quality=quality, claim_confidence=confidence, publication_status=publication, sources=refs))

    positive(46, HATCHER, "Halene Hatcher", "confirmed",
             "The exact distinctive name appears in a federal appointment notice that explicitly identifies her OSS cartography service.",
             "Halene Hatcher was an instructor in geography at Peabody College from 1942 to 1944. The federal notice also identifies "
             "her OSS work, but does not give the exact transfer date or rule out overlap in 1944.",
             "exact name, geography and 1942–44 faculty queries, government appointment notice and institutional archive",
             [index_ref(46), ref("school", support="supports"), ref("peabody")],
             "Compare the Box 319 personnel file and George Peabody College faculty records to date her shift to OSS.",
             "documented_prewar_employer_found", "peabody-org", "Instructor in geography", "employment", "1942", "1944",
             "Teaching years as reported; OSS start and possible overlap not dated",
             ("Nashville", "Tennessee", "United States"), "strongly_date_bounded", quality=A)
    positive(44, HASTINGS, "Wendell Hastings", "high_confidence",
             "A distinctive exact name plus middle-name expansion links the contemporary report and AFS record. The ambulance "
             "history independently names the same volunteer and later OSS connection.",
             "Wendell Morse Hastings volunteered as an American Field Service ambulance driver in France in 1940. The contemporary "
             "report describes this work as unpaid; it is not an employer or an immediate predecessor assignment.",
             "exact and Morse variants, personal AFS roster, March 1940 press and separate wartime affiliation discovery",
             [index_ref(44), ref("afs", support="supports"), ref("crimson", support="supports"), ref("ambulance-history")],
             "Check Box 319 for the exact Army-to-OSS transfer and any civilian employer between volunteering and military entry.",
             "completed", "afs-org", "Volunteer ambulance driver", "volunteer", "1940", "1940",
             "Service year; exact dates and intervening assignments not inferred",
             (None, None, "France"), "documented_prewar", variants=["Wendell Morse Hastings"])
    positive(30, HASKELL, "John H. F. Haskell", "confirmed",
             "The 1946 trade press links the colonel's name and Exchange office; the archival study connects the same Exchange "
             "officer to the OSS role independently documented by the January 1944 telegram.",
             "Civilian financial directories list John Haskell as a vice president of the New York Stock Exchange in 1939 and 1942. "
             "The records do not establish his final day at the Exchange or uninterrupted service before his Army assignment.",
             "New York Stock Exchange officer directories, the named colonel in the contemporary trade press, and his documented OSS assignment",
             [index_ref(30), ref("finance-1939", support="supports"), ref("finance-1942", support="supports"),
              ref("finance-1946"), ref("finance-bio", support="supports"), ref("frus")],
             "Compare the Box 318 personnel file and Exchange officer correspondence to date leave and determine his final civilian appointment.",
             "documented_prewar_employer_found", "nyse-org", "Vice president", "employment", "1939", None,
             "Listed in 1939 and 1942; appointment, leave and end dates not established",
             ("New York", "New York", "United States"), "documented_prewar", quality=C, number=2)

    return dict(bundle_version=VERSION, reviewer="Before OSS page 197 closing archival reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    result = build()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
