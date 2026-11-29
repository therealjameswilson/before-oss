"""Reproduce closing page 178 reviews from checked records and named leads."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C
from scripts.generate_batch1088_opening_bundle import DATE, MATCH

P = "b1088-p178-close-"
REVIEWER = "Before OSS page 178 closing reviewer"
OUTPUT = ROOT / "research/evidence-page178-granger-through-gray_batch-1088_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1088.csv"
GRAVESON = "7fd1080b-7ff7-5454-9a69-9e3579939d8d"
GRAY = "c0c97a40-3f23-5754-9e4d-33df392b99dc"
GRAY_MATCH = (
    "The distinctive name Carroll Gray and lieutenant-colonel rank agree in the OSS index, the May 1943 Official Register, "
    "and Robert Bishop's 1949 recorded reference to Lt. Col. Gray on OSS-related duty. Neither publication is a transfer order."
)
GRAVESON_MATCH = (
    "The distinctive surname, given name and middle initial match the 1933 call book's U.S. Naval Reserve officer and the "
    "obituary's named naval communications officer in the OSS. The published scholarly archival note independently identifies "
    "a wartime Commander Graveson in OSS records. The obituary and index describe different points in rank; the later "
    "George Lewis Graveson Jr. was of school age during the war and is a different person."
)
REDUNDANT = (
    "The nonshared protected field and full indexed name agree. Two official Army records were compared byte by byte in private; "
    "their name, date, occupation and other service-data fields agree. Only trailing fields differ. Both archival occurrences "
    "are preserved; they support one observation, not two jobs or two people."
)
ARMY = (
    (10, "7d87ad5b-ed0d-525b-b8a5-5d335b0f1c2b", "Jack W. Grant", 287,
     ("7ea87595-cbc2-555d-9485-0d6578e7e4fa", "c4d79a37-0715-5ece-a8f8-2ba940a6d064"),
     "1942-01-16", "105", 171, "general office clerk", REDUNDANT,
     "The matching category names no office or employer. Keep the two Army occurrences but do not duplicate the occupation."),
    (15, "022282c2-1be7-5d16-8315-f1a4a0fcd62c", "Warren P. Grant", 287,
     ("e667eaac-73cd-5387-bf81-2b5cd04a8727",), "1942-10-13", "583", 175,
     "mechanic or repairman, not elsewhere classified", MATCH,
     "The code is residual; it identifies neither an employer nor a type of machinery. The Warren Grant Magnuson records are a different name."),
    (31, "765f7b92-6e0d-542e-8933-fb8b64628352", "Howard B. Graves Jr.", 288,
     ("2a9597ce-4378-5ff7-9820-c9ce7a9fabcf",), "1943-09-20", "476", 173,
     "toolmaker, die sinker or die setter", MATCH,
     "The category does not distinguish a precise trade or workplace. The name, suffix and protected field were checked without publishing the field."),
    (33, "798f63b3-9091-5c4d-9681-d134e6560209", "Clarence E. Gravitt", 288,
     ("c0d1e23e-0f05-5b01-bb32-c71e88259999",), "1943-06-25", "101", 171,
     "bookkeeper or non-bank cashier", MATCH,
     "The preserved Grauitt filing has no protected concordance; do not transfer this category to it. Older directories list possible namesakes and no concordant employer."),
    (46, "d8207198-b9a8-5424-bd13-6314104859e5", "Marvin M. Gray", 288,
     ("125e7ee8-1977-5afa-9e03-d5a4ae5fe748", "66100b71-810e-58b0-84b7-b0c1c7d71664"),
     "1942-07-14", "402", 173, "bakery-products production, not elsewhere classified", REDUNDANT,
     "The concordant category names no bakery or firm and is not linked to a different Marvin Gray by a common surname."),
)

# Only independently checked documents (including the index) count as reviewed sources.
CASES = """1|2025e3d0-9a97-52b4-8910-d683ff635f20|Kenneth Granger|287|1|identity|Kenneth Granger, wartime agencies, civilian employment, military registers|The uninitialed filing has no independent date-bound workplace or cross-service identifier. Later civil and common-name records are unassigned.
2|434a0ba4-a27b-5f17-afda-ca560d155a15|Raymond Granger|287|4|archive|Raymond Granger and Granger Raymond, French S/Lt, SHD and Resistance memorials|GR 16 P 268077, a memorial naming Raymond Granger at Pont Lasveyras and a local occupation account point to a same-name farmer in Dordogne. They do not independently establish the indexed rank or this candidate's link to Box 287. Do not assign the farming occupation from name and nationality alone.
4|5036a60d-8a41-5c74-837f-73f024180ddd|Albert M. Grant|287|1|identity|Albert M. Grant and Albert Grant, WWII rosters and 1940 employment|Surname matches and different-initial Commonwealth and U.S. records do not establish the M-initial identity and an earlier position.
5|6609a490-3489-543a-bb56-8268991e97ef|Eleanor J. Grant|287|1|identity|Eleanor J. Grant and Eleanor Grant, government and university records, occupation|Civil and family listings with that first name do not supply two independent identifiers for the J-initial person or employment before OSS.
6|5ee2f6ee-6ec8-5fce-99b6-6e05822f9eac|Francis C. Grant Jr.|287|1|archive|Francis C. Grant Jr and Francis Grant, contemporary directories and military records|The suffix must be retained. Earlier physicians and professionals with similar names do not establish the identity or an appointment for the indexed Junior.
9|09e71239-e19f-51ef-9180-f9b3ac6be7b8|Isabella H. Grant|287|1|archive|Isabella H. Grant, Isabella Grant, wartime civilian appointment and directories|Neither the H initial nor a separate wartime clue links institutional or surname discovery to this filing. No named job or school is assigned.
11|0d060efc-d9e4-5b36-b9d3-086b8c80357d|Joseph J. Grant|287|1|identity|Joseph J. Grant and Joseph Grant, wartime Army and Navy rosters and older work search|Service and cemetery names did not provide both the J initial and independent corroboration of this person's wartime or civilian identity.
13|8c8fafde-0089-5f69-83a9-7381a6d5eb9d|Raymond A. Grant|287|1|identity|Raymond A. Grant, Raymond Grant, service and manufacturing or other occupation discovery|Shorter name sources do not distinguish this A-initial filing. Do not merge with Granger, or derive a job from similar-name records.
16|dcac219e-6eea-5631-8c30-ed2dc9c0aa1e|William C. Grant|287|1|identity|William C. Grant, Pfc Grant, wartime roster and trade records|The printed Pfc grade does not independently tie the common name to a particular enlistment or job; retain the index and compare the original protected fields only in private.
17|0b54c4aa-eafb-5167-ad28-1e11d5863651|Evelyn Grantham|288|2|archive|Evelyn Grantham, wartime correspondence, institutional records and civil roles|The postwar Auchincloss genealogy mentions an Evelyn Grantham. The nearby service description does not establish her own wartime work or identify the OSS filing.
20|0b39657c-b477-598a-9ec3-ddb4116208e5|Ettore H. Grassi|288|2|archive|Ettore H. Grassi, Ettore Grassi, Italian and United States wartime personnel and prior work|The index gives Capt without branch. The Italian campaign context and different-given-name Rino Grassi do not identify this H-initial captain or his work. Do not infer nationality from the surname.
21|7918ff99-00ed-5e77-be1b-c9e51bcb9a21|Rooco T. Grasso|288|1|archive|Rooco T. Grasso, Rocco Grasso and Ross search variants, military and period occupation|The PDF prints Rooco. Rocco remains a search form. A differently named Grasso in a state service roster is not evidence of this person's occupation or earlier unit.
22|2fc9db80-4c9e-5f8b-8022-18ad06ed5926|Martin J. Grau Jr.|288|1|archive|Martin J. Grau Jr, Martin Grau, federal and regional work records|No independent period identity supports dropping Jr or attaching a modern or uninitialed namesake's affiliation.
23|3b836da8-5764-509a-8aa3-8d5ce276ed80|Clarence E. Grauitt|288|1|identity|Clarence Grauitt and Clarence Gravitt, Box 288 printed filings and prior-work sources|The printed Grauitt row lacks the protected field used for the separate Gravitt crosswalk. A similar name in the same box is grounds for comparing the folders, not a merge or a transferred Army observation.
24|9891735e-0888-58bb-9aa6-f2981f6e21b2|Marietta G. Graul|288|1|archive|Marietta Graul, Marietta G. Graul and period government and institutional discovery|Some matches use Marietta as a place name. No independently dated workplace corroborates the G-initial wartime filing.
26|46e0a9e3-e24f-59be-b85a-2b1a3f0a0364|Edgar A. Graves|288|2|identity|Edgar A. Graves, Edgar Graves, institutional memorials and military or earlier work|Hamilton College's catalogue names its historian as Edgar B. Graves, not the A-initial filing. Do not transfer his academic or civilian positions.
27|c0a67f98-9c1e-5fea-a75c-84fdf9493947|Harold N. Graves Jr.|288|4|identity|Harold N. Graves Jr, Princeton Listening Center, FCC wartime records and lieutenant or OSS cross-reference|Period accounts document a Harold Graves Jr moving from the Princeton Listening Center to the FCC's broadcast monitoring work. The institutional retrospective prints D in one passage; other works use N. No independent military rank, branch or personnel-order crosswalk ties the broadcast officer to the Box 288 lieutenant. Do not conflate OWI, FCC and OSS.
28|3a31e3f5-fc37-5b75-ad09-e4c98bbbf9a7|Lilliam M. Graves|288|1|archive|Lilliam M. Graves, Lillian and Lilliam Graves variants, 1940 directories and civil appointments|The original reads Lilliam. An alternate given name is not an authorized correction; no independently matched period employer.
29|88dda4aa-8c57-5585-8825-99e2ba51b5e7|Roosevelt Graves|288|1|identity|Roosevelt Graves, earlier music and other occupation leads, military or government wartime records|The published musical namesake and surname-only service references do not tie that musician's work to the uninitialed index filing.
30|e4d35928-8c55-538c-9336-ee98b485c248|Rosalind W. Graves|288|1|archive|Rosalind W. Graves, Rosalind Graves, occupation directories and wartime federal records|No employer or school can be tied to the W-initial row with an independent wartime identifier; abbreviated civil names are not a match.
34|3e1e1bd0-e383-5599-8916-7f18b363c504|Sydney J. Gravitz|288|2|identity|Sydney J. Gravitz, Sidney Gravitz, wartime unit reports and earlier civilian employment|A 1945 unit report gives Sydney Gravitz as a military officer but does not print J or establish a crosswalk to this filing and a date before OSS. A later Sidney Gravitz is not assigned.
35|6d304776-d797-5b8a-8fe9-2f92f5236fed|Alvin L. Gray|288|1|identity|Alvin L. Gray, Alvin Gray, period employment and U.S. service sources|Uninitialed service and later Texas newspaper hits do not independently corroborate the L-initial index person or earlier work.
40|74d2189b-4795-5369-bec8-99847ecf34e4|Harold E. Gray|288|1|identity|Harold E. Gray and Harold Gray, war units, federal roles and earlier civilian work|No E-initial wartime role has independent corroboration; the common name does not resolve which employment, if any, preceded OSS.
41|04b82bbd-ba23-550d-96bf-23d57c6fd936|Helen P. Gray|288|1|identity|Helen P. Gray, Helen Gray, period institutions and wartime appointments|Uninitialed library, newspaper or civil-service mentions do not establish P and a distinct wartime link.
42|98147400-e282-59b0-a140-9081616b570e|John H. Gray|288|1|identity|John H. Gray and John Gray, wartime rosters and earlier occupations|The common name is not enough to attach a profession or unit; neither an older historical John Gray nor a modern namesake applies.
43|a0ee947d-83e8-5372-921d-f3483d65bc94|Jordon L. Gray Jr.|288|1|archive|Jordon L. Gray Jr, Jordan Gray and surname variants, military and period directories|The PDF reads Jordon and Jr. No independent file confirms Jordan as an alternate or a named job for this filing.
44|08978684-69ed-5b97-b091-3f83dfc13a3b|Juanita Gray|288|2|identity|Juanita Gray, Juanita E. Gray, wartime federal work and library accounts|The Washington Navy Yard worker and Denver library honoree are meaningful discovery candidates but do not establish the wartime identity of the uninitialed index filing. No role is assigned on name alone.
45|2e6caef6-d42c-5422-bd38-14f4b9f94160|Kay R. Gray|288|1|identity|Kay R. Gray, Kay Gray, Katherine search alias and wartime directories|A longer given name is not documented. No dated civilian appointment, corroborated R initial or independent archival cross-reference is established."""

LEADS = {
    2: ("SHD GR 16 P 268077: https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf ; "
        "Pont Lasveyras memorial: https://cdm24.fr/locations/pont-lasveyras/ ; "
        "local occupation account: https://genealogieencorreze.eu/wp-content/uploads/2025/03/Monuments-commemoratifs-de-la-Correze-et-du-nord-du-Lot.pdf"),
    17: "Auchincloss family history (discovery only): https://www.seekingmyroots.com/members/files/G000048.pdf",
    26: "Hamilton College catalogue: https://www.hamilton.edu/applications/catalogue/archive/catalogue2010.pdf",
    27: ("September 1942 Foreign Service Journal: https://afsa.org/sites/default/files/fsj-1942-09-september_0.pdf ; "
         "Imperial War Museums paper: https://www.iwm.org.uk/sites/default/files/files/2018-11/The%20American%20%28FBIS%29%20Side%20of%20the%20Story%20-%20August%20Imholtz%20.pdf ; "
         "FBI investigator's 1943 interview on former Princeton administrator Harold Graves Jr.: https://documents2.theblackvault.com/documents/fbifiles/historical/MaxKoischwitz-fbi1.pdf"),
    34: "23rd Tank Destroyer Group wartime report: https://tankdestroyer.net/images/stories/ArticlePDFs2/23rd_Gp_Unit_Hist-16_pages.pdf",
    44: "Denver Public Library, 2016 naming history: https://www.denverlibrary.org/sites/dplorg/files/2016/08/072116_meeting_materials.pdf",
}
NEXT = {
    2: "Compare Box 287 with original SHD GR 16 P 268077; independently verify rank and unit before assigning the documented candidate's occupation.",
    23: "Compare the separate Grauitt and Gravitt folders in Box 288 for a documented identity crosswalk.",
    27: "Compare Box 288's lieutenant with the Princeton Listening Center's personnel file and FCC/OSS appointment papers. Confirm initial, grade and dates.",
    32: "Request the Box 288 and Naval Reserve orders, especially the Third Naval District-to-OSS chronology. Compare the original Western Electric personnel record and UK SOE file HS 9/613/1.",
    33: "Confirm the coded occupation with a contemporary work record; do not use it to resolve the separate Grauitt filing without a crosswalk.",
    37: "Compare original Box 288 orders with the 1943 register and original November 1943 memorandum. Establish the end of Army Service Forces duty and first OSS attachment.",
}


def build_bundle():
    sources = [dict(s, key=P + slug, access_date=DATE) for s, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 287–288", locator="Printed PDF p. 178",
                      rights_notes="Printed forms visually checked. Protected fields withheld.")
    sources[1].update(locator="ASNEF.FIN.DAT; private comparison of the identity, date, grade and occupation fields",
                      rights_notes="No protected identifiers, raw records or private offsets reproduced.")
    sources[3].update(locator="Physical PDF pp. 171, 173 and 175; occupational codes",
                      rights_notes="Categories are observations, not proof of a named employer.")
    sources += [dict(source(P + slug, *metadata), access_date=DATE) for slug, *metadata in (
        ("register", "https://www.govinfo.gov/content/pkg/GOVPUB-CS1-c8a32080209c260c6988fbc61590627a/pdf/GOVPUB-CS1-c8a32080209c260c6988fbc61590627a.pdf#page=117",
         "Official Register of the United States, 1943", "United States Civil Service Commission", "United States Government Publishing Office",
         "1943", "Printed p. 99, physical p. 117; Army Service Forces, Resources and Production Division. Roster as of May 1, 1943", A),
        ("bishop", "https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0030.pdf",
         "Interviews with Subject: memorandum to the Assistant Director of Special Operations", None, "CIA FOIA Reading Room",
         "1949-08-08", "Robert Bishop file, vol. 2; numbered paragraph 34 names Lt. Col. Carroll Gray", A),
        ("obituary", "https://www.genlookups.com/nh/webbbs_config.pl/noframes/read/36",
         "George Lewis Graveson obituary", None, "New Hampshire obituary and death-notice archive, GenLookups",
         None, "Page 36, name-bearing death notice; earlier civilian jobs, July 1941 leave and Navy chronology", "D_correlative_or_secondary"),
        ("calls", "https://www.leehite.org/callbooks/Spring_1933_Radio_Amateur_Callbook.pdf",
         "Radio Amateur Call Book Magazine, spring 1933", None, "Radio Amateur Call Book Magazine; digital scan",
         "1933", "W2LR entry; name, reserve rank and call sign; residential details excluded", C),
        ("gould", "https://www.researchgate.net/publication/328112648_German_Anti-Nazi_Espionage_in_the_Second_World_War_The_OSS_and_the_Men_of_the_TOOL_Missions",
         "German Anti-Nazi Espionage in the Second World War: The OSS and the Men of the TOOL Missions", "Jonathan S. Gould",
         "Intelligence and National Security; author's bibliographic entry", "2018", "Archival note citing RG 226 HAMMER mission transcript of June 27, 1945", C),
        ("erpi", "https://www.westernelectric.com/library", "Western Electric Library", "Western Electric", "Western Electric",
         None, "Historical film-sound section: Electrical Research Products Incorporated and Western Electric relationship", B),
    )]
    organizations = [
        dict(key="army-service-forces", canonical_name="United States Army Service Forces", historical_name="Army Service Forces",
             aliases=["Army Service Forces", "ASF"], organization_type="wartime United States Army command",
             sector="military", country="United States", normalization_notes="The branch shown in the 1943 register is preserved in the person's role title."),
        dict(key="att", canonical_name="American Telephone and Telegraph Company", historical_name="American Telephone and Telegraph",
             aliases=["AT&T"], organization_type="telecommunications company", sector="business_and_industry", country="United States"),
        dict(key="fruit", organization_id="f5250954-fa58-5254-a86c-d91e0a90e8ba", canonical_name="United Fruit Company",
             historical_name="United Fruit Company", organization_type="agricultural and shipping company", sector="business_and_industry",
             country="United States", active_dates="1899-1984", normalization_notes="Historical company name preserved; not replaced by a successor brand."),
        dict(key="weaf", canonical_name="WEAF", historical_name="WEAF", organization_type="radio station",
             sector="journalism_and_media", city="New York", state_or_region="New York", country="United States",
             normalization_notes="The named station is not silently substituted with its later network owner."),
        dict(key="erpi", canonical_name="Electrical Research Products, Inc.", historical_name="Electrical Research Products Incorporated",
             aliases=["ERPI"], organization_type="motion picture sound engineering subsidiary", sector="engineering_science_and_technology",
             country="United States", normalization_notes="The obituary expands ERPI differently. The company's historical library and Library of Congress identify Incorporated; preserve obituary form on the claim."),
        dict(key="western", canonical_name="Western Electric Company", historical_name="Western Electric",
             organization_type="electrical equipment and communications company", sector="engineering_science_and_technology",
             country="United States", normalization_notes="Do not collapse earlier ERPI employment into the parent-company leave notice."),
        dict(key="reserve", organization_id="1b90fcf6-604d-588b-8a30-7bb08c930c6f", canonical_name="United States Naval Reserve",
             historical_name="United States Naval Reserve", aliases=["U.S. Naval Reserve", "USNR"], organization_type="naval reserve component",
             sector="military", country="United States", normalization_notes="Existing canonical military organization reused."),
        dict(key="third", canonical_name="United States Navy, Third Naval District", historical_name="Third Naval District",
             organization_type="United States Navy district", sector="military", country="United States",
             normalization_notes="Contemporary organization name is retained. Active-duty district communications is distinct from the earlier reserve commission."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, name, box, status, identity, match, note, query, count, *, rejection=False, variants=None):
        action = NEXT.get(row) or f"Compare the original Box {box} file with an independent dated identity and earlier employment or assignment."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            manual_review_required=identity != "high_confidence" or status == "needs_temporal_review",
                            archival_review_priority="high", next_action=action, name_variants=variants))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 178/{row}: "{name}" with WWII OSS and earlier work; {query}.',
                             query_variant_type="exact_variant_period_archival_employment_review",
                             started_at=DATE + "T07:09:00-05:00", completed_at=DATE + "T07:18:30-05:00", outcome="source_reviewed",
                             sources_reviewed=count, candidate_sources_rejected=int(rejection), rejection_reasons=note if rejection else None,
                             research_notes=" ".join(filter(None, (note, LEADS.get(row)))), next_action=action,
                             attempt_number=1, research_agent_version="before-oss-b1088-page178-close-v1"))

    def add(slug, pid, org, as_found, role, relation, precision, statement, evidence, match, timing, refs, *, confidence="medium",
            quality=A, basis="temporal_relation_uncertain", day=None, last=False):
        common = dict(key=P + slug, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affiliations.append(dict(common, identity_confidence="high_confidence", organization_key=org, organization_name_as_found=as_found,
                                 relationship_type=relation, employer_name_status="named" if relation == "employment" else None,
                                 role_title=role, occupation=role if relation == "unknown" else None, start_date=day,
                                 end_date=day if relation == "unknown" else None, date_precision=precision, last_civilian_pre_service=last,
                                 pre_oss_temporal_basis=basis, research_notes=timing))
        claims.append(dict(common, affiliation_key=common["key"], claim_type="last_civilian_pre_service" if last else
                           "occupation" if relation == "unknown" else "other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=match,
                           temporal_assessment=timing, match_notes=match, sources=refs))

    for row, pid, name, box, candidates, date, code, page, role, match, note in ARMY:
        add(f"army-{row}", pid, None, None, role, "unknown", "Army-entry observation only",
            f"The {date} Army entry records the civilian category: {role}.", f"Army occupation group {code}. {note}", match,
            "The Army entry date documents the observation, not a specific job interval or date of OSS recruitment.",
            [ref("army", f"Army entry {date}; protected fields withheld; {len(candidates)} concordant occurrence(s)"),
             ref("code", f"Physical PDF p. {page}, category {code}"), ref("tech", context=True),
             ref("index", f"Printed PDF p. 178 row {row}, Box {box}", context=True)], day=date)
        record(row, pid, name, box, "occupation_only_found", "high_confidence", match, note,
               f"name variants, earlier work discovery, Army protected concordance and codebook; {role}", 3 + len(candidates))

    add("gray-asf", GRAY, "army-service-forces", "Army Service Forces", "chief, Administrative Branch, Resources and Production Division",
        "military_assignment", "Observed as of May 1, 1943; not an appointment date",
        "The 1943 Official Register lists Lt. Col. Carroll Gray as chief of the Administrative Branch, Resources and Production Division, Army Service Forces.",
        "Printed p. 99 gives his rank and exact title. Bishop's later interview independently names a Lt. Col. Carroll Gray in the OSS context.",
        GRAY_MATCH, "A dated wartime roster and later OSS reference do not prove his first OSS attachment or the immediately preceding post.",
        [ref("register"), ref("bishop", context=True), ref("index", "Printed PDF p. 178 row 37, Box 288", context=True)],
        confidence="high")
    record(37, GRAY, "Carroll Gray", 288, "needs_temporal_review", "high_confidence", GRAY_MATCH,
           "Army Service Forces duty on the roster date is established. The November 1943 X-2 title appeared in an OCR listing only; the underlying item was not verified. No direct transfer or civilian job is assigned.",
           "Lt. Col. Carroll Gray, 1943 Official Register, Robert Bishop papers, original X-2 memorandum 0000214140", 3)

    def graveson(slug, org, as_found, role, rel, precision, claim, paraphrase, timing, refs, *, last=False, confidence="medium",
                 quality="D_correlative_or_secondary", basis="documented_prewar"):
        add(slug, GRAVESON, org, as_found, role, rel, precision, claim, paraphrase, GRAVESON_MATCH, timing,
            [*refs, ref("index", "Printed PDF p. 178 row 32, Box 288", context=True)],
            confidence=confidence, quality=quality, basis=basis, last=last)

    for slug, as_found, role, precision, text, note, cites in (
        ("att", "American Telephone and Telegraph", "legal department messenger", "May 1918 to 1924, reported",
         "An obituary credits Graveson with messenger work in AT&T's legal department.", "A much earlier civilian job; overlapping reserve activity is not civilian employment.", [ref("obituary")]),
        ("fruit", "United Fruit Company", "ship radio operator", "Reported hire in September 1924",
         "An obituary reports that United Fruit Company hired Graveson as a ship radio operator.", "No named ship or later wartime relationship is asserted.", [ref("obituary")]),
        ("weaf", "WEAF", "radio station work", "Reported start in March 1925",
         "An obituary reports that Graveson went to work at radio station WEAF.", "The reported start predates WEAF's acquisition by NBC; the precise end or payroll date is not given.", [ref("obituary")]),
        ("erpi", "Electrical Research Products International (ERPI)", None, "Reported hire in September 1928",
         "An obituary reports that Graveson joined ERPI, a Western Electric subsidiary.", "Earlier civilian work; employer abbreviation preserved, normalized separately using Western Electric's corporate history.", [ref("obituary"), ref("erpi", context=True)]),
    ):
        graveson(slug, slug, as_found, role, "employment", precision, text,
                 "The obituary is the source for Graveson's personal job chronology.", note, cites)
    graveson("western", "western", "Western Electric", None, "employment", "On leave at the reported July 1941 active-duty call-up",
             "An obituary identifies Western Electric as Graveson's last civilian employer before his wartime Navy duty.",
             "The notice says he took leave from Western Electric when he went on active Navy duty in July 1941, before his OSS posting.",
             "The last civilian role is named at the employer level only; the Navy sequence intervenes. The source does not give a separate payroll history.",
             [ref("obituary"), ref("gould", context=True)], last=True)
    graveson("reserve", "reserve", "USNR", "ensign, U.S. Naval Reserve", "military_assignment", "Attested spring 1933",
             "The spring 1933 call book lists George L. Graveson as an ensign in the U.S. Naval Reserve.",
             "The contemporary call book explicitly gives the rank and service. It is not an appointment order or an employer directory.",
             "A documented earlier reserve affiliation, not active duty or the role immediately before OSS.",
             [ref("calls"), ref("obituary", context=True), ref("gould", context=True)], confidence="high", quality=C)
    graveson("district", "third", "Third Naval District", "Navy communications duty", "military_assignment", "Active duty reported from July 1941; assignment end not specified",
             "The obituary places Graveson in Third Naval District communications before his overseas OSS communications work.",
             "The notice describes the district as his first active-duty posting. An OSS scholarly reference links Commander Graveson to a 1945 record.",
             "This is a reported military sequence, not a dated direct transfer. Neither the first OSS day nor the last day in the district is established.",
             [ref("obituary"), ref("gould", context=True)], basis="probable_immediate")
    record(32, GRAVESON, "George L. Graveson", 288, "needs_temporal_review", "high_confidence", GRAVESON_MATCH,
           "The obituary is the only inspected source for the earlier civilian jobs and July 1941 leave. Its employer sequence is qualified; the contemporary reserve entry and scholarly wartime record corroborate identity. An inaccessible radio journal was not used as evidence.",
           "George Lewis Graveson, Western Electric, call-book reserve commission, OSS communications, and archival references", 6,
           variants=["George Lewis Graveson"])

    for case in CASES.splitlines():
        row, pid, name, box, count, kind, query, note = case.split("|", 7)
        row = int(row)
        record(row, pid, name, int(box), "requires_archival_review" if kind == "archive" else "needs_identity_review",
               "unresolved", "No independent concordance establishes both the indexed identity and a prior position.",
               note, query, int(count), rejection=row in (17, 20, 26, 44))
    return dict(bundle_version="batch-1088-page178-close-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            for candidate in row[4]:
                writer.writerow(("candidate_match", candidate, "accepted", row[9], REVIEWER, "army-page178-close-v1"))
