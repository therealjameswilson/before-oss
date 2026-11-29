"""Generate the remaining row-specific reviews for OSS personnel index page 171."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1081-p171-"
REVIEWER = "Before OSS page 171 reviewer"
OUTPUT = ROOT / "research/evidence-page171-glass-through-glucksman_batch-1081_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1081.csv"
DATA = """1|ee5d41be-09e1-56a8-8860-fc571ec5aea0|Bryan P Glass|275|Bryan Pettigrew Glass is a plausible candidate. The published death notice establishes the complete uncommon name; Texas Tech's institutional history dates the Oklahoma A&M position to 1946. The retrievable records did not corroborate the reported earlier wartime identity or establish an employer before OSS. Do not transfer the postwar faculty position.
2|376454cd-d818-5e55-ab1a-a154e41bde6c|David L Glass|275|The second-lieutenant grade is printed. Wartime burial and military indexes produce several David Glass names; none corroborates the middle initial, grade, and a second independent identifier. No unit or employer attributed.
4|b3f9b436-e5bb-52a8-a704-495a8ca0ea7b|Gerald R Glass|275|The protected Army field and exact initialed name agree. The 1943 civilian classification is motor-vehicle mechanic or repair worker. It does not identify the shop, whether he was self-employed, or the timing of an OSS transfer.
6|532695e0-b6c3-5e60-9223-e8927b8af0d6|Parnell P Glass|276|A May 1944 OSS board report names Corporal Parnell P. Glass and matches the protected index field privately. It explicitly states that he transferred to the OSS from a replacement depot in Italy. The report's draftsman position is after transfer, not an earlier civilian job.
7|b9ec91f0-0dc9-5a54-8302-eeca5756d22c|Sheldon B Glass|276|Initialed and uninitialed searches found later namesakes and unrelated indexed text, not a dated wartime identity bridge. Do not infer an academic, military, or professional role from those hits.
8|3248a71f-c8b0-5240-a27c-64f9f2930f03|Edward Glassmeyer Jr.|276|The 1945 Army record agrees with his indexed name, suffix and protected field; the OSS Society memorial gives Princeton in 1936 and wartime OSS. FRASER's 1946 trade journal independently links the named Junior to Blyth & Co. It does not establish his pre-OSS start date. The broad Army professional category is not evidence of a named financial employer.
9|2ce1a142-f25f-52e5-834c-8e2a910fad97|Thomas J Glatzmayer|276|The printed second lieutenant is not established as the Kentucky Thomas Glatzmayer in later death records. Shared surname and a military cemetery listing alone do not establish a 1940s unit or employer. Preserve his J initial.
10|eae5d53c-af23-58ed-acd0-c4df380ebab7|William A Glatzmayer|276|A World War I machine-gun battalion roster is a surname lead, not a corroborated match for the second lieutenant indexed here. Keep the A initial and do not copy either the older soldier's unit or Thomas's record.
11|f22e088d-419b-5875-9483-cb23aaf19b70|E F Glavin|276|A military award reference identifies OSS colonel Edward James Francis Glavin. Although the grade agrees, E. F. is not a demonstrated alternate index form for him. The intervening J and the two separately printed Edward J. Glavin filings make allocation uncertain.
12|c35f3a9a-b7b8-5c92-962f-e8a6a211edd7|Edward J Glavin|276|Edward James Francis Glavin's OSS award synopsis is a plausible same-name lead, but the indexed line lacks a differentiating field. The next same-name filing is separately represented. Do not assign West Point or an earlier Army posting to either solely on the name.
13|fcaf04a4-9dbf-5f27-9d6a-681bf9c7325d|Edward J Glavin|276|The second Edward J. Glavin entry bears a protected field, but the reviewed award synopsis and accessible wartime source do not cross-reference it. This record cannot inherit the first row's identity or the E. F. colonel's grade.
14|9b541d2b-0e55-5166-b3cb-a7f027ba1915|Raymond J Glaze|276|Wichita local indexes and wartime casualty searches did not supply a match to Raymond J. plus an independent OSS identifier. Recent Ohio results are not evidence of the wartime person's work.
15|422af803-f699-5e5d-9828-49a06a988b09|William H Glazier|276|Two identically named index entries have different protected fields. No Army crosswalk connects the first filing to the second. The Boxford obituary and other Glazier references do not support assigning this person's pre-OSS work.
16|d2138c67-1436-5672-addb-bdc6c50972cb|William H Glazier|276|The private Army match applies only to this second row. The July 1943 civilian field is a broad professional category, not a disclosed profession or employer. The distinct protected field on the other filing is not overridden.
17|3a2865af-3435-56e9-89b6-7e5c3d240db8|C L Gleason|276|The filed C. L. initials are not expanded. Later Connecticut newspaper and Louisiana local-index references do not distinguish this person. Do not associate the record with either separately indexed Gleason officer.
20|70ab33ea-cd68-5a8a-9066-ce3be236149e|Winifred M Gledhill|276|The Winifred, Winnifred and initialed searches produced parish and register names without a second identity link. The different-middle-initial candidate and British service searches do not support an employment or service assignment for this filing.
21|b0d2a6bf-6622-5081-a17c-5eb1b54a54b2|Jose Gleicher|276|Jose, José, and Josef discovery did not substantiate a wartime identity. The London Gazette entry for Aron Gleicher and other geographically misleading matches are not the indexed person. No nationality or occupation is inferred from names.
22|40f20756-27d1-56c1-8e0f-5709460586ca|Julien E Gleize|276|The exact name and protected field agree in Army data, but the November 1946 entry is after OSS ceased. No civilian code or transportation assignment is carried back into the OSS period. The modern chef namesake is not this filing.
23|82d13f27-1a13-52b7-8899-b9c3c52aac1b|Albert F Glenn|276|A nonshared protected field supports the 1942 Army match, and the code records the mining engineer category. It does not name a mine or company. Other Glenn records and a World War II surname roster do not identify a workplace.
24|c6099e0e-5e01-5187-a1c6-c75f65313fff|Carlene Glenn|276|Published same-name notices concern much later people or do not establish the identity in this uninitialed wartime filing. A 1940 census-index lead does not resolve the name or identify an employer.
25|e6546011-bd1e-5e0c-b2ed-7266208a3a9e|Curtis Glenn|276|The May 1941 protected Army match corroborates the obituary's 1921 birth year and Army Air Corps branch. The obituary identifies the IX Troop Carrier Command and later OSS recruitment in 1944. The entry's skilled metalworking group is a civilian occupation observation, not a named employer. The separately documented wartime casualty is not this person.
26|953fecff-7c87-55ff-9973-d45b973f46c6|Emmett M Glenn|276|The private grade is printed, but name and grade searches did not produce an independent match for Emmett M. Local name indexes and an athletic record do not establish an Army unit or prior job.
27|7e7ee1e4-ab45-5f90-9575-17724d532588|Gerald E Glenn|276|The Army candidate records Gerald E. Glen with one n. Agreement on a protected field makes it plausible, but no independent source reconciles the spellings. Hold the civilian occupation code and do not attribute a career in radio.
28|df1b4bfc-25aa-5ac1-afb3-d457fd3587e7|J F Glenn|276|No given name is verified beyond J and F. Multiple geographic census and family-history results cannot expand the initials or determine a wartime identity. No Glenn namesake's employment is assigned.
29|61d4563a-81a7-5748-ab67-3a7bc5760594|James W Glennen|276|Akron's university bulletins locate a same-name James W. Glennen in the 1940s and 1950s, but do not connect that academic to OSS or establish employment before his attachment. Seek a personnel cross-reference before using the appointment.
31|6530084d-1866-5792-a9d7-738bbf5d45a6|Stanley Glickman|277|The exact uninitialed name and nonshared protected field match the February 1943 Army entry; the amended code denotes students. No school is named. Later same-name artist references are not used to supply a school, work or OSS chronology.
32|9e5bb65e-9dc4-53cc-8ad7-eaf746dabaa5|Frederick D Glidden|277|EBSCO explicitly links the complete uncommon name Frederick Dilley Glidden to 1943–44 OSS employment. The Illinois Center for the Book and bibliographic records establish his pen name Luke Short and earlier income from fiction. No producing film studio or individual periodical is identified as his employer.
33|9b21ebbb-4898-5213-97d9-dd7acebf2335|Harold W Glidden|277|The Institute for Advanced Study lists Harold W. Glidden in 1937–38. A university-hosted archival study identifies the same scarce name as an OSS linguist and analyst, and the State Department published the complete initialed name in the same field. An institute membership is not an employment or payroll appointment.
36|fe08f8c8-d985-52b3-bcea-30ba4ec71229|Frank G Glore|277|Regional obituary indexes and a cemetery list do not establish the G-initial wartime identity or a prior employer. Do not substitute the similar Glore or Glore investment-business names without a person-specific record.
37|1e7923e4-857b-5419-b75a-33e981df773c|Anthony Glorioso|277|The original CAF-2 grade is civilian, not commissioned rank. Published obituaries and a Vietnam-era casualty entry do not link the uninitialed wartime person to a named job. Do not attribute modern public-sector employment.
38|611bde7d-4b73-5f35-89a3-64b7a353e76c|Beverly B Glover|277|The B-initial name and 1940 census discovery yielded no corroborated wartime identity. Modern same-name results and unsourced family trees were excluded. A shared surname does not link this person to the other Glover filings.
39|d3ca3b0e-d31f-5fde-8ca8-83d946870e7a|Elkins D Glover|277|Exact and initial-free searches led to surname occurrences in unrelated census indexes; no result ties the uncommon given name and D initial to an official wartime record or named employer.
40|7507aeaa-90b5-525e-954b-ccd4720dbd13|Herbert B Glover|277|The veteran burial and transport history results did not link the B-initial person to this OSS filing. Other Herbert Glover names are not accepted as identities, and no occupation is assigned.
42|d2b4db81-ea3d-5352-acc4-755b5385eac8|Martha B Glover|277|Regional marriage indexes, grave transcriptions and same-name leads do not link the B-initial entry to a prewar employer or verified original wartime record. Do not expand the initial or combine household records.
43|c0341e86-a4c1-5934-9e73-136ca6fb327a|Walter A Glowicki|277|The full indexed name and a nonshared field support the January 1944 Army entry. Its amended code signifies students, not a specific school or paid employer. Cemetery and later family-name results do not identify where he studied.
44|e3717441-0c29-52d9-bcdf-769b50aa1bd4|John I Gluckman|277|Wartime searches and Gluckmann variants did not identify a record with the I initial and an independent OSS link. Do not use the scholarly Gluckman surname results or assign work from Herbert Glucksman's different filing.
45|3fbeb5db-4680-5022-a625-fff2974c22d2|Herbert A Glucksman|277|The 1949 Proceedings of the IRE biography provides a possible identity lead with prewar science degrees and later Eleventh Air Force service. It does not document OSS or match a unique identifier. Do not publish education or an Air Force posting for the indexed person until it is corroborated."""
ROWS = {int(n): (pid, name, int(box), note) for n, pid, name, box, note in
        (line.split("|", 4) for line in DATA.splitlines())}
ARMY = {
    4: ("49014c3a-942c-5ed8-922c-f9ec1d181139", "accepted", "1943-07-13", "581", 175, "motor-vehicle mechanic or repair worker"),
    8: ("70d7c4f1-33b8-5f95-a28e-1f58c8ceb989", "accepted", "1945-05-02", "039", 171, None),
    16: ("a26477f9-6d01-5832-ae9a-712e255db7c8", "accepted", "1943-07-07", "039", 171, None),
    22: ("77047649-7896-5d5f-b960-158c4f7a8a5f", "accepted", "1946-11-06", "174", 172, None),
    23: ("14d51dfe-40a3-5f50-8a23-26e5e0b6bd8a", "accepted", "1942-03-14", "020", 171, "mining engineer"),
    25: ("193661d7-0eca-50ca-94e8-c5472ef76158", "accepted", "1941-05-14", "487", 174, "blacksmith, forge worker, or hammer operator"),
    27: ("d4d48a99-d516-541a-a982-b4a59ce2f654", "plausible", "1943-08-28", "061", 171, None),
    31: ("5f9150ca-0ec0-5f4b-a030-50bbdb94f562", "accepted", "1943-02-08", "992", 304, "student"),
    43: ("a115dca0-7d5a-5814-88f8-3c51a892b4ce", "accepted", "1944-01-17", "992", 304, "student"),
}
FORMS = {1: "Bryan Pettigrew Glass; Baylor; Texas Tech; Oklahoma memorial", 2: "David Glass; second lieutenant",
         4: "Gerald Glass; 1943 enlistment and motor-vehicle work", 6: "Parnell Glass; OSS board proceedings in Italy and civilian trade",
         7: "Sheldon Glass; 1940 and WWII military records",
         8: "Edward Glassmeyer Jr.; Princeton; Blyth & Co.; FRASER; OSS Society", 9: "Thomas Glatzmayer; Kentucky obituary and military roster",
         10: "William Glatzmayer; World War I New York roster and WWII lieutenant", 11: "E. F. Glavin; Edward James Francis Glavin; Army Register and awards",
         12: "Edward Glavin; OSS colonel; West Point 1927", 13: "Edward J. Glavin; protected comparison; OSS Colonel Glavin",
         14: "Raymond Glaze; Wichita local indexes", 15: "William Glazier; Boxford obituary and duplicate filing",
         16: "William H. Glazier; 1943 Army entry and separate filing", 17: "C. L. Gleason; CL Gleason; newspaper and directory",
         20: "Winnifred Gledhill; Winifred Gledhill; parish and service indexes", 21: "José Gleicher; Josef Gleicher; wartime references in Spanish and English",
         22: "Julien Gleize; 1946 enlistment; contemporary occupation", 23: "Albert Glenn; 1942 Army; mining engineer",
         24: "Carlene Glenn; 1940 census and obituaries", 25: "Curtis Glenn; Army Air Corps; IX Troop Carrier Command; 1944 London",
         26: "Emmett Glenn; Army private; local newspaper indexes", 27: "Gerald E. Glen; radio; 1943 Army", 28: "J. F. Glenn; 1940 census variants",
         29: "James Glennen; University of Akron bulletins", 31: "Stanley Glickman; 1943 Army; student and later artist name",
         32: "Frederick Dilley Glidden; Luke Short; independent fiction; newspaper reporting", 33: "Harold Wilfred Glidden; Institute for Advanced Study; ASOR; Near East research",
         36: "Frank Glore; obituary and military records", 37: "Anthony Glorioso; CAF-2; World War II civilian staff",
         38: "Beverly Glover; 1940 census and wartime staff", 39: "Elkins Glover; 1940 census and earlier work", 40: "Herbert Glover; veterans and transportation records",
         42: "Martha Glover; prewar census and newspapers", 43: "Walter Glowicki; 1944 Army; student category",
         44: "John Gluckman; Gluckmann; WWII employment", 45: "Herbert A. Glucksman; Institute of Radio Engineers; Eleventh Air Force; 1939–1942"}
ACTION = {6: "Review Box 276 and replacement-depot orders for the named depot and date; seek civilian employment before May 1941.",
          8: "Seek Box 276 and Princeton class files or period Blyth & Co. personnel records. A 1946 employer listing does not by itself date a pre-OSS hire.",
          11: "Compare the E. F. colonel and each Edward J. Glavin folder in Box 276 with original Army personnel orders; only then assign the award biography.",
          12: "Compare both Edward J. Glavin folders in Box 276 with the West Point officer's service papers; preserve the E. F. filing separately.",
          13: "Compare the protected field privately with original military orders for Edward James Francis Glavin. Do not deduplicate the two lines without this check.",
          22: "Seek earlier orders and civilian work in Box 276. Do not use the November 1946 Army entry as the pre-OSS date.",
          25: "Request Box 276 and IX Troop Carrier Command transfer orders for the exact attachment and any earlier civilian workplace.",
          32: "Review Box 277 and original bylines, contracts, or a contemporary directory for named newspaper employment and dated Hollywood work.",
          33: "Request Box 277 and Institute for Advanced Study member file, box 48; compare correspondence and original appointment records for paid status and transition.",
          45: "Request Box 277 and cross-reference the 1949 technical biography with military orders before publishing an earlier role."}


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "technical", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 275–277", locator="Printed PDF p. 171, separately preserved rows",
                      rights_notes="Protected fields are checked privately and are not published.")
    sources[1].update(locator="ASNEF.FIN.DAT; name, protected field, entry date and selected fields checked privately")
    sources[3].update(locator="Code No. 30, numerical and amended listings, physical pp. 171–175 and 304")
    sources += [dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("caserta", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full", "Office of Strategic Services board proceedings, Caserta",
         "Office of Strategic Services", "Hoover Institution Library & Archives", "1944-05-04", "Physical PDF p. 18, entry LXVIII, Parnell P. Glass; protected field withheld", A),
        ("glassmeyer", "https://www.ossreborn.com/files/OSS_Sum10_Final.pdf", "The OSS Society Journal, Summer/Fall 2010",
         None, "The OSS Society", "2010", "Printed p. 69, In Memoriam, Edward Glassmeyer; Princeton degree, OSS service and later investment career", B),
        ("princeton", "https://alumni.princeton.edu/sites/default/files/2021-01/1936.pdf", "Class of 1936 annual giving record",
         "Princeton University", "Princeton University Alumni", None, "Class of 1936; Edward Glassmeyer as later class agent. Identity context only", B),
        ("blyth", "https://fraser.stlouisfed.org/title/commercial-financial-chronicle-1339/may-30-1946-554591/fulltext",
         "The Commercial and Financial Chronicle, May 30, 1946", None, "The Commercial and Financial Chronicle; FRASER, Federal Reserve Bank of St. Louis",
         "1946-05-30", "Vol. 163, no. 4494, section 1; Ed. Glassmeyer, Jr. listed with Blyth & Co. in 1946", C),
        ("curtis", "https://www.moneyandking.com/obits/curtis-glenn/", "Curtis Glenn", None, "Money & King Funeral Home", "2020",
         "Military service chronology; Army Air Corps, IX Troop Carrier Command, and 1944 OSS recruitment", C),
        ("frederick", "https://www.ebsco.com/research-starters/history/frederick-dilley-glidden", "Frederick Dilley Glidden", None,
         "EBSCO Research Starters", None, "Life's Work and early-career discussion; independent story income and Washington OSS employment 1943–44", C),
        ("illinois", "https://illinoisauthors.org/php/getSpecificAuthor.php?uid=6252", "Frederick Dilley Glidden",
         "Illinois Center for the Book", "Illinois Center for the Book", None, "Pen name, early reporting, agent and independent Western writing", B),
        ("ias", "https://www.ias.edu/sites/default/files/library/page/DO.MEMBERS.html", "Records of the Director’s Office: Member Files",
         "Institute for Advanced Study", "Institute for Advanced Study Archives", None, "DO.MEMBERS, Box 48, Glidden, Harold W., 1937–38", B),
        ("harold", "https://escholarship.org/uc/item/0t00c8pw", "At the Crossroads of Empire: The United States, the Middle East, and the Politics of Knowledge, 1902–2002",
         "Osamah Feisal Khalil", "University of California, Berkeley; eScholarship", "2011", "Chapter on wartime Middle East expertise; recruitment of Glidden and later Cairo posting. Identity context, not IAS remuneration", C),
    )]
    organizations = [
        dict(key="depot", canonical_name="U.S. Army replacement depot in Italy", historical_name="Replacement Depot in Italy",
             organization_type="unidentified military replacement depot", sector="military", country="Italy",
             normalization_notes="The period source gives a generic depot description, not a named or numbered post."),
        dict(key="princeton", organization_id="ad6bb38c-850a-50e4-b092-d33163c93875", canonical_name="Princeton University",
             historical_name="Princeton University", organization_type="university", sector="academia_and_research", city="Princeton",
             state_or_region="New Jersey", country="United States", normalization_notes="Existing canonical organization reused; student status is not employment."),
        dict(key="air", organization_id="d650668f-3d88-5d56-a8bf-eb791a0a2b59", canonical_name="United States Army Air Corps", historical_name="Army Air Corps",
             aliases=["U.S. Army Air Corps"], organization_type="military branch", sector="military", country="United States",
             normalization_notes="The official Army merged file supplies the branch code at entry. This military assignment is not treated as a civilian employer."),
        dict(key="troop", canonical_name="IX Troop Carrier Command", historical_name="IX Troop Carrier Command", organization_type="military command", sector="military",
             normalization_notes="Separate from the branch at enlistment; the formal date of the move to OSS remains unverified."),
        dict(key="ias", canonical_name="Institute for Advanced Study", historical_name="Institute for Advanced Study", organization_type="research institute",
             sector="academia_and_research", city="Princeton", state_or_region="New Jersey", country="United States",
             normalization_notes="The separate Institute for Advanced Study is not Princeton University; this record is a member affiliation."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []
    ident = {6: "confirmed", **dict.fromkeys((4, 8, 16, 22, 23, 25, 31, 32, 33, 43), "high_confidence"),
             **dict.fromkeys((1, 11, 12, 13, 27, 29, 45), "probable")}
    statuses = {4: "occupation_only_found", 6: "requires_archival_review", 8: "needs_temporal_review",
                16: "requires_archival_review", 22: "needs_temporal_review", 23: "occupation_only_found",
                25: "requires_archival_review", 31: "occupation_only_found", 32: "documented_prewar_employer_found",
                33: "requires_archival_review", 43: "occupation_only_found"}

    def ref(slug, context=False, locator=None):
        return dict(source_key=P + slug, support_type="context_only" if context else "supports", locator_override=locator)

    def add(row, slug, kind, wording, evidence, timing, quality, confidence, refs, **aff):
        pid, _, box, note = ROWS[row]
        common = dict(key=P + slug, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="publish_qualified" if confidence == "medium" else "published")
        if aff:
            affiliations.append(dict(common, identity_confidence=ident[row], research_notes=timing, **aff))
        claims.append(dict(common, affiliation_key=P + slug if aff else None, claim_type=kind, claim_text=wording, evidence_paraphrase=evidence,
                           temporal_assessment=timing, identity_match_assessment=note, match_notes=note,
                           sources=[*refs, ref("index", True, f"Printed PDF p. 171, row {row}, Box {box}")]))

    add(6, "parnell-depot", "immediate_pre_oss_affiliation", "Parnell P. Glass transferred to OSS from a U.S. Army replacement depot in Italy.",
        "The May 1944 OSS board report explicitly identifies the depot as the point of transfer and lists his later OSS duties separately.",
        "The board records the direct sequence but does not give the name or number of the depot or an exact transfer date.", A, "confirmed", [ref("caserta")],
        organization_key="depot", organization_name_as_found="Replacement Depot in Italy", country="Italy", role_title="Army serviceman",
        relationship_type="military_assignment", immediate_pre_oss=True, pre_oss_temporal_basis="explicit_immediate", date_precision="Transfer described by May 1944")
    add(8, "glassmeyer-princeton", "other_pre_oss_affiliation", "Edward Glassmeyer Jr. graduated from Princeton University in 1936, before his wartime Army and OSS service.",
        "The OSS Society memorial gives both the Princeton graduation and wartime service; Princeton's own class record corroborates the cohort.",
        "The 1936 graduation predates the war. The evidence addresses student status, not campus employment or a subsequent hiring date.", B, "high",
        [ref("glassmeyer"), ref("princeton", True), ref("army", True), ref("blyth", True)], organization_key="princeton", organization_name_as_found="Princeton University",
        relationship_type="student", role_title="undergraduate student", end_date="1936", date_precision="Graduated 1936; start date not verified", pre_oss_temporal_basis="documented_prewar")
    add(25, "curtis-air-corps", "other_pre_oss_affiliation", "Curtis Glenn entered the U.S. Army Air Corps in May 1941, before his 1944 OSS recruitment.",
        "The protected-field Army entry supplies the date and branch, which agree with the pre-OSS service in the published life account.",
        "The Army entry predates his recruitment by about three years; the date of his reassignment within the Army is unstated.", A, "high",
        [ref("army", locator="Army entry 14 May 1941; Air Corps branch"), ref("technical", True), ref("curtis")],
        organization_key="air", organization_name_as_found="United States Army Air Corps", role_title="Army Air Corps serviceman", relationship_type="military_assignment",
        start_date="1941-05-14", date_precision="Army entry observed May 14, 1941", pre_oss_temporal_basis="documented_prewar")
    add(25, "curtis-ix-command", "other_pre_oss_affiliation", "Glenn served with IX Troop Carrier Command before being recruited for OSS in 1944.",
        "The published account names the command and then describes OSS recruitment. The matched Army record corroborates his earlier air service, not his exact wartime orders.",
        "It is the last named unit before OSS in the account, not an independently verified direct transfer between commands.", C, "high", [ref("curtis"), ref("army", True)],
        organization_key="troop", organization_name_as_found="IX Troop Carrier Command", role_title="military serviceman", relationship_type="military_assignment",
        date_precision="Wartime, before the reported 1944 recruitment", pre_oss_temporal_basis="probable_immediate")
    add(32, "glidden-fiction", "other_pre_oss_affiliation", "Frederick Dilley Glidden earned income as an independent fiction writer under the pen name Luke Short before OSS.",
        "His author biographies distinguish selling fiction through a literary agent from previous newspaper reporting and from his Washington OSS employment.",
        "The published narrative places independent writing before his 1943 OSS work. It does not establish a single immediate predecessor or employment by a magazine or studio.",
        B, "high", [ref("frederick"), ref("illinois")], relationship_type="self_employment", role_title="independent Western fiction writer",
        occupation="fiction writer", date_precision="Documented in the 1930s; precise start and cessation unknown", pre_oss_temporal_basis="documented_prewar")
    add(32, "glidden-reporting", "other_pre_oss_affiliation", "Glidden previously worked as a general reporter for Midwestern newspapers.",
        "The state author directory and reference biography give his reporting before his independent writing, without identifying the newspaper employers.",
        "The reporting came before his fiction career and before OSS. The original appointments and employment dates remain unspecified.", B, "high",
        [ref("illinois"), ref("frederick")], relationship_type="employment", employer_name_status="unnamed", role_title="general reporter",
        date_precision="Before documented independent writing; dates unspecified", pre_oss_temporal_basis="documented_prewar")
    add(33, "harold-ias", "other_pre_oss_affiliation", "Harold W. Glidden was affiliated with the Institute for Advanced Study in 1937–38.",
        "The institute's member-file list provides the name and years. The archivally grounded wartime study identifies the Middle East specialist with OSS service.",
        "The membership years predate OSS. Employment, salary, a subsequent job and any direct transition are not established by the member-file entry.", B, "high",
        [ref("ias"), ref("harold", True)], organization_key="ias", organization_name_as_found="Institute for Advanced Study", role_title="institute member",
        relationship_type="professional_affiliation", start_date="1937", end_date="1938", date_precision="1937–38 affiliation, not employment dates", pre_oss_temporal_basis="documented_prewar")

    for row, (_, _, day, code, page, role) in ARMY.items():
        if not role:
            continue
        student = role == "student"
        add(row, f"army-{row}", "other_pre_oss_affiliation" if student else "occupation",
            f"The {day} Army entry records the civilian category: {role}.",
            f"Army code {code} describes a category, not a named {'school' if student else 'employer'}.",
            "This is an Army-entry observation, not a work or enrollment interval or proof of the immediate OSS predecessor.",
            A, "medium", [ref("army", locator=f"Army entry {day}; protected field withheld"), ref("technical", True), ref("code", locator=f"Physical p. {page}, classification {code}")],
            relationship_type="student" if student else "unknown", role_title=role, occupation=role, start_date=day, end_date=day,
            date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")

    extra_names = {8: ["Edward Glassmeyer"], 32: ["Frederick Dilley Glidden", "Luke Short"]}
    # Only source material actually reviewed is counted, not uninspected hits.
    checked = {1: 3, 4: 3, 6: 2, 8: 5, 10: 2, 11: 2, 12: 2, 13: 2, 16: 3, 22: 2, 23: 3, 25: 4, 27: 2, 29: 2, 31: 3, 32: 3, 33: 4, 43: 3, 45: 2}
    rejection = {1, 2, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 24, 25, 27, 28, 29, 31, 36, 37, 38, 39, 40, 42, 44, 45}
    for row, (pid, name, box, note) in ROWS.items():
        status = ident.get(row, "ambiguous")
        action = ACTION.get(row, f"Compare Box {box} with a contemporary occupational or military record before assigning a named employer or pre-OSS posting.")
        updates.append(dict(person_id=pid, identity_status=status, identity_evidence=note, research_status=statuses.get(row, "needs_identity_review"),
                            manual_review_required=status not in ("confirmed", "high_confidence"), archival_review_priority="high", next_action=action,
                            name_variants=extra_names.get(row)))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index PDF p. 171/{row}: "{name}" with OSS, wartime and 1940s occupation; variants and source context: {FORMS[row]}.',
                             query_variant_type="exact_name_wartime_archival_and_occupation_discovery", started_at=DATE + "T04:50:40-05:00",
                             completed_at=DATE + "T04:59:00-05:00", outcome="source_reviewed", sources_reviewed=checked.get(row, 1),
                             candidate_sources_rejected=int(row in rejection), rejection_reasons=note if row in rejection else None,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1081-page171-v1"))
    return dict(bundle_version="batch-1081-page171-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, (cid, disposition, *_) in ARMY.items():
            writer.writerow(("candidate_match", cid, disposition, ROWS[row][3], REVIEWER, "army-page171-v1"))
