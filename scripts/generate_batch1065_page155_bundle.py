"""Reviewed research outcomes for page 155, excluding the Frechtling checkpoint."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1064_opening_bundle import ROOT, source

OUTPUT = ROOT / "research/evidence-page155-fraser-french-review_batch-1065_2026-11-28.json"
A = "A_direct_official"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
PREFIX = "b1065p155-"

COHORT = """1|7b429e28-209b-585b-ba26-88a3ea721249|Campbell H Fraser
2|e37dc059-c5ac-527b-9578-555424f4e3c2|David A Fraser
3|75b73a7d-8830-55b6-a150-f201a41dcb83|Edgar L Fraser
4|6303af25-3d81-55cd-a86c-7ed372384f65|James J Fraser
5|379d6250-6a43-59b9-aaa0-63a53b5d9381|Lois B Frauenheim
6|127e79dc-d4e9-5f82-a783-e482567fce06|Samuel M Fraulino
7|4bb362d5-a4d2-5f8d-aef1-e9910b8402be|John N Fraunhoffer
8|45b91d70-88a5-583c-8770-d07c1368812e|Floyd R Frazee
9|4f91d200-88c0-55a7-a0e7-262016f1610b|James W Frazee
10|c880ea82-8b65-5a81-8670-deffd52b22b3|William H Frazer
11|1a8b21f7-6059-5b78-84bc-f590b797ba5c|Robert M Frazier
13|fbd050e3-a2b0-5295-867a-32b40c52080f|Mary A Frederick
14|9ae5d854-d5e2-5f6f-a88a-8bc525c59296|William C Frederick
15|1f7bcae2-f40a-5b77-8acc-919fcc693c58|Joseph J Fredericks
16|2846c867-eff4-521b-9e36-e56e3c670b1f|Harold K Frederickson
17|91a72f64-a44c-5ab8-af99-4e0d28fcbfbc|Madison M Frederickson
18|22969092-a308-568f-92ab-1aff252586f6|Oliver J Frederiksen
19|639a4e30-5285-5147-8e9e-37147f053062|Genevieve E Fredsall
20|a5d5b1c6-d765-5be1-bb20-bbe67812c26a|Richard H Free
21|7a77126b-73d3-545a-8241-04c7c30b5b22|Elizabeth Freedman
22|5f68c1ec-9a68-5aaf-b963-1dc8d71e525e|Jerome Freedman
23|8a502138-3a1a-5e11-971d-9cf5d25a862c|Wayne A Freeland
24|a5ad16d7-4795-5933-adc1-541e06443303|A W Freeman
25|5256863c-0dda-5931-b003-9a584ca9ec1a|Barbara J Freeman
26|fc37c86f-5196-588f-84df-d96caca5911a|Douglas H Freeman
27|e1a33a2e-7e98-5378-a192-71b116130120|Hamner G Freeman
28|dbb5d61f-5574-504d-b2f4-fd91b0e6df49|Jacob B Freeman
29|bc9eeec3-2f5d-5e25-857f-65b176699241|James D Freeman
30|72455482-a610-5b40-9aca-bde6fbfa8004|Jeffrie D Freeman
31|b19028e8-0488-5e40-87da-bbe472bbabd9|Jerome D Freeman
32|c6566bd2-710c-5d3e-a0e5-77e96df87af1|John L Freeman
33|37f9765a-3e32-5dfe-9581-471430084e25|Kenneth H Freeman
34|e9daa815-c84f-5177-9696-3264bd290855|Lois J Freeman
35|bdd3fad7-8d6e-5369-b994-04d7bd9124aa|Rosamond L Freeman
36|6ad1a17f-66ca-5101-b955-89f315b3694a|Truman W Freeman
37|60395935-f498-5e87-9617-4e1d172817a2|Wade H Freeman
38|7f1bd107-64c6-5264-a0b4-4b0022e8964d|William G Freeman
39|ab0f19ce-1ae3-5341-ba10-14094f21fb3c|Christian M Freer
40|6adddc1d-cb03-55da-916b-911a14fcc933|Sidney Freidberg
41|1b44f28a-e061-5e73-830b-2156d06946ed|Herbert H Freidlein
42|7d1f7b43-4c93-5a91-b3e3-a1bf31d10a50|Beatrice M Freidson
43|29524057-a6d8-5f5f-b942-05504ae28cec|Martin G Freim
44|c0087f43-f3ec-5772-abf9-52b121c3bc7f|Paul Freisvold
45|c633989b-a704-55df-a6ef-59a8e86d5b8d|William Fremd
46|b639cbc3-fdf8-527c-a0a7-9a3daaa2f05f|Blanche W French"""
ROWS = {int(row): (pid, name) for row, pid, name in (s.split("|") for s in COHORT.splitlines())}
ARMY = {
    4: ("1942-10-29", "134", "shipping and receiving clerk", 171),
    7: ("1942-07-14", "721", "miner or mining-machine operator", 174),
    14: ("1942-12-26", "760", "filling-station or parking-lot attendant", 174),
    15: ("1943-07-07", "797", "apprentice in other construction or hand trades", 175),
    26: ("1943-02-16", "932", "construction occupation, not elsewhere classified", 174),
    28: ("1942-05-09", "175", "salesperson", 171),
    33: ("1943-05-06", "125", "office machine operator", 171),
    37: ("1942-01-20", "760", "filling-station or parking-lot attendant", 174),
    41: ("1943-01-07", "316", "farm hand on a general farm", 172),
    45: ("1942-08-04", "517", "pattern or model maker, except paper", 174),
}
ABSENT = {10, 23, 31, 36}
IDENTITY_REVIEW = {1, 3, 6, 18, 20, 21, 22, 24, 29, 30, 31, 32, 38}
DETAILS = {
    1: "The printed British A note supports searching British records but cannot identify a regiment or employer. Seek a full middle name and a London Gazette or personnel-file link.",
    2: "No graded or named service link established in the online search; keep this A-initial entry separate from Campbell H and the other Fraser rows.",
    3: "The printed captain grade narrows the inquiry. Initials in Canadian naval materials have no corroborated link to the index; do not infer Canadian or naval service.",
    4: "The Army crosswalk provides a dated clerk category, not a named shipping firm or port.",
    5: "The interview questions distinguish USDA finance work from the October 1941 start at the wartime office; formal OSS did not yet exist.",
    6: "The matching full-name obituary supplies a documentary lead, not an independent link to this index record or a dated pre-OSS employer.",
    7: "The Army mining code groups different kinds of mine work and names no mining company or commodity.",
    8: "The printed second-lieutenant grade is a clue for commissioning and assignment records, not evidence of an employer.",
    9: "Separate the W-initial civil and service search from the neighboring entry for Floyd R Frazee.",
    10: "No eligible identifier hit; keep the indexed Frazer spelling separate from Frazee and Frazier unless independent evidence connects them.",
    11: "The M-initial second-lieutenant entry lacks a supported match to earlier civilian work; the neighboring Frazer spelling is distinct.",
    13: "The A initial is needed to distinguish Mary Frederick leads. Seek a full given/middle name and dated civilian record.",
    14: "Army code 760 does not distinguish filling stations from parking lots and cannot identify an oil company.",
    15: "The indexed surname ends in s. An official entry supports only the grouped apprenticeship category; no trade employer is named.",
    16: "No exact early employer established. Preserve K initial and Frederickson spelling when comparing civil and personnel sources.",
    17: "Use the uncommon given name with the printed M initial in the original file. Do not conflate with the neighboring K-initial Frederickson.",
    18: "Cornell's alumni notice is a possible identity lead only. Degree attendance would not establish university employment.",
    19: "The Supreme Court journal documents admission to practice, not court employment or a law firm. Later directory evidence is used only to assess identity.",
    20: "Same-name wartime casualty leads did not independently connect the H-initial entry to Box 250.",
    21: "The index supplies no middle initial; the name-only matches cannot distinguish this person from other Elizabeth Freedmans. Seek another identifier.",
    22: "Later professional leads do not attest earlier employment or supply an independent Box 250 bridge; do not substitute Jerome D Freeman.",
    23: "The eligible Army identifier has no hit in the frozen file; that absence does not refute military service or identify a job.",
    24: "Both given-name elements are initials. Obtain a spelled-out name before attaching a namesake biography.",
    25: "No dated employment record and independent OSS link established. Obtain a documented full middle name or locality.",
    26: "The grouped Army code names no construction specialty, firm, or oil company.",
    27: "The Shanghai tobacco business and the U.S. Army Air Forces pathway are separate relationships. The directory does not supply the exact civilian exit date.",
    28: "The Army sales category does not name an employer, product, industry, or place of work.",
    29: "James D Freeman has a common name; do not borrow dates or assignments from other D-initial Freeman entries.",
    30: "The original spells the given name Jeffrie. Query Jeffrey only as a discovery variant, not as a correction or a merged Jerome record.",
    31: "The eligible Army identifier returned no match; no employment copied from the neighboring Jeffrie D Freeman or the distinct Jerome Freedman.",
    32: "Because this name has many historical matches, require an independently dated OSS assignment and a second identifier before accepting a biography.",
    33: "The T-4 grade is indexed separately. The Army entry reports office machine work without naming an office.",
    34: "Do not substitute the nearby Lois B Frauenheim interview; the surname and middle initial differ.",
    35: "Retain Rosamond and L as printed. Alternate vowel spellings are search leads, not documented identity variants.",
    36: "No eligible Army hit and no corroborated link between educational leads and this W-initial record.",
    37: "The indexed private grade and code 760 do not establish either work for a particular oil company or work at a filling station rather than a parking lot.",
    38: "Common-name matches need independent identifiers. Do not borrow the civilian records of any other Freeman on the page.",
    39: "The printed major grade is useful for comparison with military directories, but no pre-OSS posting is established.",
    40: "Search Freidberg and common vowel-order variants separately. No independent evidence supports changing the printed spelling.",
    41: "The Army and the independent Iowa sources spell the surname Friedlein. The original printed form Freidlein is preserved under Box 252.",
    42: "Search the printed Freidson and M initial first. No independent record confirmed that a differently spelled name is this person.",
    43: "Retain Freim as printed; no confirmed early employer or evidence for a longer spelling.",
    44: "No dated employer record supplies the needed connection to the indexed Freisvold entry; preserve spelling.",
    45: "The Army observation identifies an occupational category but no employer; it is not evidence for an older same-name educator.",
    46: "No corroborated dated workplace and Box 250 identity link for the W-initial entry.",
}


def ref(key, locator=None, context=False):
    return dict(source_key=PREFIX + key, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    refs = [dict(old, key=PREFIX + key, locator=loc) for old, key, loc in
            zip(prior_official_sources(), ("index", "army", "tech", "codes"), (
                "PDF p. 155, visually checked rows 1–46",
                "ASNEF.FIN.DAT; exact private identifier crosswalk and individually reviewed spelling variant",
                "Physical pp. 44–46, name, entry date, nativity and occupational layout",
                "Physical pp. 169, 171, 172, 174 and 175; Code No. 30",
            ), strict=True)]
    refs[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 249, 250 and 252",
                   rights_notes="Protected identifiers withheld.")
    found = [
        ("board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full",
         "Office of Strategic Services: Report of Board of Officers", "Office of Strategic Services, Board of Officers",
         "Millard Preston Goodfellow papers, Hoover Institution Library & Archives", "1944-05/1944-06",
         "Cairo interviews, section XX, Frauenheim, Lois B, Civilian; questions on joining and previous finance work", A),
        ("history", "https://www.archives.gov/research/military/ww2/oss", "OSS Records", "National Archives",
         "National Archives", None, "Origins section; COI and June 13, 1942 establishment of the OSS", A),
        ("napier", "https://www.ossreborn.com/files/OSS_Sum10_Final.pdf",
         "Remembering Her OSS Father: Lt. Col. Hamner Freeman", "Cameron Freeman Napier", "The OSS Society Journal",
         "2010 (Summer/Fall)", "Printed p. 37; prewar Shanghai employment and 1944 Air Force-to-OSS chronology", D),
        ("directory", "https://www.histsyn.com/1980/01/directoryandchronicle1937part055.html",
         "The Directory and Chronicle for China, Japan, Corea, Indo-China, Straits Settlements, Malay States, Siam, Netherlands India, Borneo, the Philippines, etc.",
         None, "Hong Kong Daily Press; Historical Laws of Hong Kong Online (HISTSYN) transcription",
         "1937", "Alphabetical list of foreign residents, Freeman, H. G.", C),
        ("firm", "https://www.histsyn.com/1980/01/directoryandchronicle1940part015.html",
         "The Directory and Chronicle for China, Japan, Corea, Indo-China, Straits Settlements, Malay States, Siam, Netherlands India, Borneo, the Philippines, etc.",
         None, "Hong Kong Daily Press; HISTSYN transcription", "1940",
         "Shanghai entries, Tobacco Trading Corporation, leaf tobacco merchants", C),
        ("air", "https://www.afhra.af.mil/Portals/16/documents/AirCommandoSongHistory/CharlesArticle.pdf",
         "Dissecting the Origins of Air-Centric Special Operations", None,
         "Air Force Historical Research Agency", None, "Fourteenth Air Force, China; unit context only", B),
        ("court", "https://www.supremecourt.gov/pdfs/journals/scannedjournals/1941_journal.pdf",
         "Journal of the Supreme Court of the United States, October Term, 1941", "Supreme Court of the United States",
         "Supreme Court of the United States", "1942-01-14", "Printed p. 129, admissions to practice", A),
        ("fredsall-cia", "https://documents3.theblackvault.com/documents/jfkfiles/jfk2023/104-10222-10000.pdf",
         "Panel of Examiners of the CIA Selection Board", "Central Intelligence Agency",
         "National Archives JFK Assassination Records Collection; document mirror at The Black Vault", None,
         "NARA record 104-10222-10000; table entry Fredsall, Genevieve E.", A),
        ("iowa", "https://www.elkader-iowa.com/East-Side-Cemetery-Burials-1.pdf",
         "East Side Cemetery burial register", "City of Elkader", "City of Elkader, Iowa", None,
         "Physical p. 9, Friedlein, Herbert H.; veteran designation", A),
        ("fried-chronology", "https://www.interment.net/united-states/iowa/veterans-burials/transcription/624.php?page=330&sort=za",
         "Veterans Buried in Iowa Cemeteries", "Department of Veterans Affairs burial records (transcribed)",
         "Interment.net", None, "Page 330, entry for Herbert Herman Friedlein; birth year, Iowa burial and wartime Army service", D),
        ("cornell", "https://ecommons.cornell.edu/bitstream/1813/27964/1/083_02.pdf",
         "Cornell Alumni News, vol. 83, no. 2", None, "Cornell University Library", "1980",
         "Alumni notice for Oliver J. Frederiksen; education and career context, identity bridge unestablished", B),
        ("fraulino", "https://www.ctinsider.com/news/article/Samuel-M-Fraulino-11910218.php",
         "Samuel M. Fraulino", None, "CT Insider, newspaper obituary archive", "2006",
         "Obituary of same-name person; identity bridge to the OSS index unestablished", C),
    ]
    return refs + [source(PREFIX + key, *args) for key, *args in found]


ORGS = [
    dict(key="usda", organization_id="309ca729-5942-5834-b601-7d25f4000e84",
         canonical_name="United States Department of Agriculture", historical_name="Department of Agriculture",
         aliases=["U.S. Department of Agriculture", "USDA"], organization_type="federal executive department",
         sector="federal_government", city="Washington", state_or_region="District of Columbia", country="United States",
         active_dates="Established 1862; cabinet department since 1889",
         normalization_notes="The obituary's historical wording is preserved in the affiliation; no bureau or office is inferred."),
    dict(key="coi", organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338",
         canonical_name="Coordinator of Information", historical_name="Office of the Coordinator of Information",
         aliases=["COI"], organization_type="federal intelligence organization", sector="federal_government",
         city="Washington", state_or_region="District of Columbia", country="United States", active_dates="1941-1942",
         normalization_notes="Existing canonical predecessor organization reused; participation is not silently converted into formal employment."),
    dict(key="tobacco", canonical_name="Tobacco Trading Corporation", historical_name="Tobacco Trading Corporation",
         aliases=[], organization_type="leaf tobacco merchant", sector="business_and_industry",
         city="Shanghai", country="China", normalization_notes="The place shown is the documented Far East branch, not the corporate headquarters. No unverified successor link."),
    dict(key="air14", organization_id="a8bdeb05-2b8b-5646-908d-c6eab09834ba",
         canonical_name="United States Army Air Forces, Fourteenth Air Force", historical_name="14th Air Force",
         aliases=["Fourteenth Air Force", "14th Air Force"], organization_type="military air force",
         sector="military", country="United States; China",
         normalization_notes="The accessible biography documents the wartime assignment but not its precise temporal relationship to OSS service."),
    dict(key="scotus-bar", canonical_name="Bar of the Supreme Court of the United States",
         historical_name="Bar of the Supreme Court of the United States", aliases=["U.S. Supreme Court Bar"],
         organization_type="court bar", sector="law", city="Washington", state_or_region="District of Columbia",
         country="United States", normalization_notes="Admission to practice is a professional affiliation, not employment by a court or a licensed attorney's law firm."),
]

LOIS = ("The uncommon full indexed name and middle initial match the heading of the contemporary OSS Board of Officers interview, "
        "whose respondent is identified as a civilian and provides her own dated work chronology.")
HAMNER = ("The distinctive name and lieutenant-colonel grade agree between Box 250 and the OSS Society article, which names Hamner Garland Freeman Jr. "
          "in OSS and whose account of his Shanghai work is corroborated by the contemporary directory's exact first and middle initials.")
GENEVIEVE = ("The uncommon exact first name, middle initial and surname agree across the original index, the January 1942 Supreme Court journal, "
             "and the later official CIA selection-board table. The latter is used for identity context only.")
HERBERT = ("Reviewed same given name and middle initial and a nonshared private identifier. The Iowa veteran register preserves the alternative Friedlein spelling. "
           "A Department of Veterans Affairs burial transcription corroborates his middle name, Iowa connection, birth year and wartime Army service. "
           "The indexed Freidlein and the Army Friedlein forms are both retained.")


def add(affs, claims, row, *, key, relation, role, start, end, precision, timing, match, statement, paraphrase,
        references, quality=A, conf="high", identity="high_confidence", basis="documented_prewar",
        org=None, raw=None, occupation=None, immediate=False, civilian=False, city=None, country=None):
    pid, _ = ROWS[row]
    key = f"{PREFIX}row{row}-{key}"
    publication = "published" if conf in {"high", "confirmed"} else "publish_qualified"
    affs.append(dict(key=key, person_id=pid, organization_key=org, organization_name_as_found=raw,
                     relationship_type=relation, role_title=role, occupation=occupation, start_date=start,
                     end_date=end, date_precision=precision, city=city, country=country,
                     immediate_pre_oss=immediate, last_civilian_pre_service=civilian,
                     pre_oss_temporal_basis=basis, identity_confidence=identity, claim_confidence=conf,
                     source_quality=quality, publication_status=publication, research_notes=timing))
    claim_type = ("immediate_pre_oss_affiliation" if immediate else "last_civilian_pre_service" if civilian else
                  "occupation" if org is None else "other_pre_oss_affiliation")
    claims.append(dict(key=key, person_id=pid, affiliation_key=key, claim_type=claim_type,
                       claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=match,
                       temporal_assessment=timing, match_notes=match, claim_confidence=conf, source_quality=quality,
                       publication_status=publication, sources=references))


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (pid, name) in ROWS.items():
        box = 249 if row < 19 else (252 if row == 41 else 250)
        index = ref("index", f"PDF p. 155, row {row}, Box {box}; protected identifier withheld", True)
        count, aliases, match, rejection = 1, None, None, None
        identity = "ambiguous" if row in IDENTITY_REVIEW else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        priority = "critical" if identity else "high"
        action = f"Examine Box {box} for {name}'s identifying details and the dated record of the last civilian job or pre-OSS assignment. {DETAILS[row]}"
        notes = [DETAILS[row], "Reviewed the original index, exact-name and variant discovery where meaningful, NARA/CIA/LoC domain searches, and dated employment/directory discovery. Search listings are not evidence."]
        if row in ABSENT:
            count += 1
            notes.append("The eligible private identifier was checked in the frozen Army bulk file and returned no entry.")
        if row in ARMY:
            date, code, category, page = ARMY[row]
            identity, status = "high_confidence", "occupation_only_found"
            match = HERBERT if row == 41 else "The official Army entry agrees with the exact or compatible name and the nonshared private identifier in the original index."
            aliases = ["Herbert H. Friedlein", "Herbert Herman Friedlein"] if row == 41 else None
            links = [index, ref("army", f"Army entry dated {date}; protected identifier withheld"),
                     ref("tech", context=True), ref("codes", f"Code No. 30, physical p. {page}, code {code}")]
            if row == 41:
                links += [ref("iowa", context=True), ref("fried-chronology", context=True)]
            count = len(links)
            add(affiliations, claims, row, key="army", relation="unknown", role=category, occupation=category,
                start=date, end=date, precision="Army-entry observation only", match=match,
                timing="This is the dated Army-entry observation, not the duration of the civilian work or evidence of its sequence relative to OSS.",
                statement=f"The Army entry dated {date} gives the civilian category {category}. It names no employer.",
                paraphrase=f"The Army record gives code {code}; the relevant printed category is {category}.",
                references=links, conf="medium", basis="temporal_relation_uncertain")
        if row == 5:
            identity, match, status, count = "confirmed", LOIS, "documented_prewar_employer_found", 3
            add(affiliations, claims, row, key="usda", org="usda", raw="Department of Agriculture",
                relation="employment", role="finance work", start=None, end=None,
                precision="Before the October 1941 start reported in the interview; exact term unknown", match=match,
                timing="In the wartime interview she describes USDA finance before the October 1941 start at the predecessor office. Formal OSS was established in June 1942; the two transitions are not conflated.",
                statement="Lois B. Frauenheim worked in finance for the Department of Agriculture before entering the wartime organization in October 1941.",
                paraphrase="The OSS interview asks about her work before the wartime organization; she identifies Department of Agriculture finance.",
                references=[index, ref("board"), ref("history", context=True)], conf="confirmed", identity=identity, country="United States")
            add(affiliations, claims, row, key="coi", org="coi", raw="OSS (October 1941 in the interview)",
                relation="government_assignment", role="finance work", start="1941-10", end=None,
                precision="Self-reported start month; individual transfer date unknown", match=match,
                timing="COI is the best-supported institutional reading of her October 1941 start. No payroll or individual transfer order was reviewed.",
                statement="Frauenheim's reported October 1941 start in wartime finance in Washington is consistent with service in the Coordinator of Information, the OSS predecessor.",
                paraphrase="The interview names finance work and the October 1941 Washington start. The National Archives dates creation of OSS to June 13, 1942.",
                references=[index, ref("board"), ref("history")], conf="medium", identity=identity,
                basis="probable_immediate", city="Washington", country="United States")
        if row == 27:
            identity, match, aliases, status, count = "high_confidence", HAMNER, ["Hamner Garland Freeman Jr."], "verified_employer_found", 5
            add(affiliations, claims, row, key="tobacco", org="tobacco", raw="Tobacco Trading Corporation",
                relation="employment", role="Far East branch manager", start="1925", end=None,
                precision="Branch founding reported in 1925; manager in 1937; returned from China in 1941",
                match=match, timing="This is the last civilian employer documented before his Army commission. The exact end date and any intervening employment are unverified.",
                statement="Hamner Freeman managed Tobacco Trading Corporation's Far East branch in Shanghai, his last documented civilian employer before military service.",
                paraphrase="The 1937 directory lists H. G. Freeman as the Shanghai manager. The memoir records his work establishing the branch in 1925 and subsequent departure for the United States before his commission.",
                references=[index, ref("napier"), ref("directory"), ref("firm", context=True)], quality=C,
                basis="strongly_date_bounded", civilian=True, city="Shanghai", country="China")
            add(affiliations, claims, row, key="air14", org="air14", raw="Fourteenth Air Force",
                relation="military_assignment", role="U.S. Army Air Forces assignment", start="1944-10", end="1944-11",
                precision="Transfer months reported in the memoir; exact dates unknown", match=match,
                timing="The memoir sequences the October Air Force transfer and the following November OSS assignment; the contemporary transfer order was not reviewed.",
                statement="Hamner Freeman was serving with the Fourteenth Air Force in China immediately before his November 1944 OSS assignment.",
                paraphrase="Napier records the October 1944 transfer to the Fourteenth Air Force and November 1944 assignment to OSS. The official Air Force history corroborates the unit's theater.",
                references=[index, ref("napier"), ref("air", context=True)], quality=D,
                basis="explicit_immediate", immediate=True, country="China")
        if row == 19:
            identity, match, count = "high_confidence", GENEVIEVE, 3
            add(affiliations, claims, row, key="scotus-bar", org="scotus-bar", raw="admitted to practice",
                relation="professional_affiliation", role="admitted to practice before the U.S. Supreme Court",
                start="1942-01-14", end=None, precision="Dated admission; earlier licensure and term not specified", match=match,
                timing="Admission is recorded before the formal establishment of OSS. Neither a court job nor a law firm, an OSS entry date, or pre-COI employment is documented here.",
                statement="Genevieve E. Fredsall was admitted to practice before the Supreme Court of the United States on January 14, 1942.",
                paraphrase="The Court's journal names Fredsall of Minneapolis among the attorneys admitted to practice that day.",
                references=[index, ref("court"), ref("fredsall-cia", context=True)])
        if row in {6, 18}:
            key, quality = ("fraulino", C) if row == 6 else ("cornell", B)
            rejection = DETAILS[row]
            count += 1
            claims.append(dict(key=f"{PREFIX}row{row}-withheld", person_id=pid, claim_type="identity",
                               claim_text="A matching-name document remains below the publication threshold.",
                               evidence_paraphrase=rejection, identity_match_assessment="No corroborated match to this specific source row.",
                               temporal_assessment="No dated pre-OSS employer established for the indexed individual.",
                               match_notes="Private discovery lead; do not carry over the affiliations.",
                               source_quality=quality, claim_confidence="low", publication_status="withheld_low_confidence",
                               sources=[ref(key)]))
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, name_variants=aliases,
                            research_status=status, manual_review_required=identity not in {"confirmed", "high_confidence"},
                            archival_review_priority=priority, next_action=action))
        variants = {1: " British Army and London Gazette", 18: " Cornell alumni", 19: " Supreme Court journal",
                    24: " initials kept intact", 27: " Shanghai and Fourteenth Air Force",
                    30: ' discovery alias "Jeffrey D Freeman"', 41: ' "Herbert H Friedlein" Iowa and wartime Army'}.get(row, "")
        attempts.append(dict(key=f"{PREFIX}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'PDF p. 155 row {row}, Box {box}: "{name}" ("Office of Strategic Services" OR "World War II" OR "1940"); NARA, CIA Reading Room and Library of Congress domain searches (not API); "{name}" (employer OR occupation OR directory){variants}',
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-28T23:34:00-05:00", completed_at="2026-11-28T23:42:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(rejection is not None),
                             rejection_reasons=rejection, research_notes=" ".join(notes), next_action=action, attempt_number=1,
                             research_agent_version="before-oss-b1065-page155-v1"))
    return dict(bundle_version="batch-1065-page155-v1", reviewer="Before OSS page 155 records review",
                sources=sources(), organizations=ORGS, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
