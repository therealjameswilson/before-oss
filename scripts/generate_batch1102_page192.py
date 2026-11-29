"""Save reviewed page 192 affiliations, Army comparisons, and unresolved leads."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1102-p192-"
VERSION = "before-oss-b1102-p192-roles-v1"
REVIEWER = "Before OSS page 192 identity and earlier affiliation reviewer"
OUTPUT = ROOT / "research/evidence-page192-roles_batch-1102_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1102_page192.csv"
ARMY_ROWS = """4|88f41e25-e98d-56d2-a485-bd27d1b243a1|William E. Hank|310|91b8c7e8-237b-50a7-ad79-ba925677a3f3|1943-02-09|186|172|salesperson or sales agent, excluding sales to consumers|The group includes 1–86, with no product, agency or business specified.
6|f74683fe-e961-5385-95c0-660905e531da|Leonard J. Hankin|311|e223109d-d25c-51b8-86a0-d296f242ab7e|1942-11-28|175|171|salesperson|A Cheyenne shop roster dates a Leonard Hankin's railroad appointment to 1950 and does not establish this filing's identity or earlier employer.
7|54a6dcbb-7d79-5e37-b58c-f74e5ce4ef2f|Robert M. Hankin|311|acc3f984-7cba-597a-810c-294893033e34|1942-09-26|993|||No definition for code 993 was verified. It does not establish unemployment, education or any occupation.
12|c1165cdd-f740-5f0e-b078-a9e940afb54d|John V. Hanline|311|9800d048-a58e-5c52-85e4-b5282c180279|1945-10-11|992|||The dated observation is after the OSS abolition date. It does not establish that he was a student before OSS or that this was his first stint in the Army.
14|fd474fcc-b714-56be-9bce-fa0f25f5942c|Harry Hann|311|e43f0ff6-b01f-5ca0-a93f-9957b00140ef|1942-10-07|732|174|construction occupation, not elsewhere classified|The broad category names no particular trade, contractor or site.
19|063a1136-b071-527f-a780-57ac3dd1ca01|Darrell B. Hannan|311|672fe311-66fa-55ca-b2d4-373b0f7368c5|1943-11-06|992|304|student|The entry gives no school, course or employer.
21|2d76d96e-066a-5974-8e75-3aab3c8e4259|James Hannigan|311|8d48ed91-aca5-5f8f-acb9-b39aabe53a3c|1943-04-23|992|304|student|The protected field separates this enlistment from namesakes; it does not identify a university or last job.
26|078fe5b2-c0ea-5e67-93c5-0b7543c9b42f|Aaron E. Hansen|311|43f9438e-712b-5187-8387-e5a53b39ef25|1943-09-09|097|171|manager or official, not elsewhere classified|This group does not identify a business, industry, government office or supervisory title.
28|10e4bd1a-68a6-59fc-b07d-62f5dfaae64d|Art Hansen|311|be74f99f-2e17-5f00-88e2-a36468915402|1945-03-16|581|175|motor vehicle mechanic or repairer|The entry prints Art. Neither an expansion to Arthur nor a garage or motor vehicle company is established.
30|9c3d36ea-273f-5c7f-9a04-595051b24fcd|Chris M. Hansen|312|0872eac8-16e2-50e7-a667-346fa893d18f|1943-03-03|579|175|railroad or carshop mechanic or repairer|The classification does not name a railroad, shop or worksite. Do not expand Chris to a different given name.
33|d6fb257e-3f01-555e-bcc5-948ccd2fc7f6|George J. Hansen|312|e947ead5-5ab2-5076-8449-a55ce73c28eb|1946-06-20|480|||The dated observation is in 1946. It is not used as evidence of pre-OSS metalwork, prior enlistment or an employer.
34|329ffe74-fb64-5111-b3ea-a4290dbfce23|Harold F. Hansen|312|8bd07847-94c5-5f07-aa43-64bbabada304|1943-07-15|095|171|public-service inspector, not elsewhere classified|The occupational group gives no agency, authority, employer or inspection specialty.
44|d8abfd24-5174-5f40-bf83-2b56ed63cfe5|Frank A. Hanson Jr.|312|dd7ddf25-a16c-5ccb-b142-ad269fd3e376|1942-11-03|064|171|surveyor|The entry agrees on the Junior suffix but supplies no agency, survey firm, industry or worksite.
45|87302b42-3f94-530c-ae0a-07277528a6d5|John T. Hanson|312|d0d5aff7-6e22-5c3f-9cba-ec1e877e3599|1945-04-30|097|171|manager or official, not elsewhere classified|A 69th Infantry Division order names a different John T. Hanson with a different protected identifier. Its service and dates do not belong to this filing."""

HANDY = "0cdaa8b1-1899-55df-909b-303edfcfb46a"
HANETON = "6853e114-e9f6-582d-b123-d1587e66b6ac"
DUUS = "9f807a54-8848-5a91-8091-df94a91a7b86"
KNUT = "4613360b-702b-59b4-91dd-5c64477416ea"
PALMERS = ("c0ed45e5-9a92-5192-94b0-2cdcc4b5dbb6", "7fcd5f0f-6bbb-5b1b-be4a-4c7c9feeb4d5")
HANDY_MATCH = (
    "The distinctive indexed name Willowdean C. Handy is given in full by the Bishop Museum and the University "
    "of Hawaiʻi regents list. The Radcliffe finding aid explicitly cross-references Willowdean Chatterson "
    "to Willowdean C. Handy. Bank Street documents the same ethnographic scholar and gives the same early fieldwork context."
)
HANETON_MATCH = (
    "The index gives the rare surname as Haneton, the first name Pierre, the rank lieutenant colonel, and a French note. "
    "The Fondation de la France Libre matches all but the one-letter spelling variant, and the French defense archive "
    "names Pierre Hanneton in parallel wartime personnel records. The exact nature of his contact with OSS is not established."
)
DUUS_MATCH = (
    "The printed lieutenant Duus Hansen carries the note British A. The UK gazette names Lieutenant Lorens Arne "
    "Duus-Hansen on the British General List, matching the distinctive name, rank, and British affiliation. "
    "Danish institutional evidence associates the same full name with the engineering career. The abbreviated filing "
    "does not itself establish OSS service or its first date."
)
KNUT_MATCH = (
    "The complete unusual name and the original Norwegian descriptor match the dated resistance report and "
    "the Norwegian Industrial Workers Museum's identification. Those sources do not establish what the indexed file "
    "contains or when, if at all, he individually entered OSS."
)
PALMER_MATCH = (
    "Both printed row names, rank and box match, but only row 38 gives a protected identifier. "
    "The other row remains a separate provisional entity. The name in the postwar surveyors register does not resolve the pair."
)


def build():
    sources = [dict(item, key=P + slug, access_date=DATE)
               for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(locator="Printed p. 192; visually reviewed name, rank and box columns",
                      archival_identifier="RG 226, Entry A1-224, Boxes 310–312")
    sources[3].update(locator="Physical PDF pp. 171–172, 174–175, 304; visually checked occupation categories")

    def src(slug, url, title, creator, repository, date, locator, quality, **extra):
        sources.append(dict(source(P + slug, url, title, creator, repository, date, locator, quality),
                            access_date=DATE, **extra))

    src("bishop", "https://hbs.bishopmuseum.org/pubs-online/pdf/bull1.pdf",
        "Tattooing in the Marquesas", "Willowdean Chatterson Handy", "Bernice P. Bishop Museum",
        "1922", "Bulletin 1; Bayard Dominick Expedition Publication 3; front matter and introduction", B)
    src("radcliffe", "https://hollisarchives.lib.harvard.edu/download_collection_pdf/sch01143.pdf",
        "Radcliffe College student files, 1890–1985: A Finding Aid", "Schlesinger Library",
        "Harvard Library", None, "RG XXI, Series 1, Box 20, student entry at finding aid p. 102", B)
    src("bank", "https://educate.bankstreet.edu/sixty-nine-bank-street/",
        "69 Bank Street, volume 2 number 1: Making a Remote Culture Vital", "Willowdean Handy",
        "Bureau of Educational Experiments; Bank Street College Archives", "1935-10",
        "October 1935 issue; contributor note on her year as a student", B)
    src("regents", "https://www.hawaii.edu/offices/bor/emeritus/MasterRegentsServedList1907PresentUpdated10-06-2023.pdf",
        "Board of Regents Members", "University of Hawaiʻi Board of Regents", "University of Hawaiʻi",
        "2023-10", "Willowdean Chatterson Handy, 1943–1948; gives year but not day or month of appointment", B)
    src("hhs", "https://core.ac.uk/download/pdf/5014322.pdf",
        "Hawaiian Historical Society, Seventy-Fourth Annual Report", "Hawaiian Historical Society",
        "Hawaiian Historical Society, via CORE", "1966", "Printed p. 49, resolution dated 20 January 1966; 1950 librarian appointment", B)
    src("french-shd", "https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf",
        "Dossiers des agents des réseaux de la Résistance", "Service historique de la Défense",
        "Ministère des Armées", None, "GR 28 P 4 299 / 44, Pierre Hanneton, cross-reference GR 16 P 285233", A)
    src("french-history", "https://www.france-libre.net/site/wp-content/uploads/2009/02/pdf_revue-n461.pdf",
        "Le ralliement de la Côte française des Somalis à la France Combattante", "Sylvain Cornil-Frerrot",
        "Fondation de la France Libre, no. 46", "2012-12",
        "Printed pp. 6–8, Djibouti, lieutenant colonel Pierre Hanneton and the colonial artillery group", C)
    src("french-biography", "https://mvr.asso.fr/hanneton/",
        "Hanneton Pierre", "Mémoire Vive de la Résistance", "Mémoire Vive de la Résistance",
        None, "Opening biography: prewar career artillery officer; separate 1942 Free French transition", C)
    src("gazette", "https://www.thegazette.co.uk/London/issue/37909/supplement/1314/data.pdf",
        "Supplement to the London Gazette, issue 37909", "The London Gazette", "The Gazette",
        "1947-03-20", "Printed p. 1314, Medal of Freedom; lieutenant, General List; protected identifier not reproduced", A)
    src("duus-lex", "https://biografiskleksikon.lex.dk/L.A._Duus_Hansen",
        "L.A. Duus Hansen", "Jørgen Hæstrup", "Dansk Biografisk Leksikon",
        "2011-07-17", "Career paragraph on 1932 training, hiring and engineering at Bang & Olufsen", C)
    src("duus-ucl", "https://discovery.ucl.ac.uk/id/eprint/1538564/1/Danish-Reactions-to-German-Occupation.pdf",
        "Danish Reactions to German Occupation", "Carsten Holbraad", "UCL Press, via UCL Discovery",
        "2017", "Section 1940–45: From Cooperation to Resistance; identifies the chief engineer at Bang & Olufsen", C)
    src("duus-museum", "https://frihedsmuseet.dk/udstillinger/10-ting-du-ikke-maa-gaa-glip-af",
        "Her er ti ting, du ikke må gå glip af på Frihedsmuseet", "Frihedsmuseet",
        "National Museum of Denmark", None, "Item 7; Lorens Arne Duus Hansen, radio engineer; identity context", B)
    src("knut", "https://www.nrhf.no/radiohistorie/SalveStaubo/SalveStaubo.pdf",
        "Rapport fra sambandssjefen", "Salve Staubo", "Norsk Radiohistorisk Forening",
        None, "Printed p. 33 and personnel table; exact spelling Knut Lier Hansen; wartime identity only", A)
    src("norway-museum", "https://www.industriarven.no/prisen-de-matte-betale/",
        "Prisen de måtte betale", "Norsk Industriarbeidermuseum", "Verdensarven i Telemark",
        None, "Biographical identification of Knut Lier-Hansen in the Norwegian resistance", B)
    src("palmer", "https://www.northwestglosurveyors.com/sites/default/files/surveyors.state.pdf",
        "Surveyors for State", "Jerry Olson", "Northwest General Land Office Surveyors",
        None, "Palmer L Hansen, Washington, first registration in 1958; postwar discovery only", C)
    src("cheyenne", "https://uphs.org/wp-content/uploads/2012/10/CheyenneShopList_1954.pdf",
        "Cheyenne shop list", "Union Pacific Railroad", "Union Pacific Historical Society",
        "1954", "Boilermaker-helper listing for Leonard Hankin, starting 1950; namesake comparison only", B)
    src("hanson-order", "https://worldwartwoveterans.org/wp-content/uploads/2024/10/69th-IN5FANTRY-DIVISION-General-Order-Part-1-of-3.pdf",
        "General Orders No. 17, Headquarters, 69th Infantry Division", "United States Army",
        "World War II Veterans archival reproduction", "1945-03-12",
        "Continuation page; namesake rejected by a different protected field", A)
    src("oss-end", "https://www.archives.gov/research/military/ww2/oss",
        "Records of the Office of Strategic Services (OSS)", "National Archives and Records Administration",
        "National Archives", None, "Agency history; abolition effective October 1, 1945", A)

    def org(slug, name, kind, sector, country, **extra):
        return dict(key=P + slug, canonical_name=name, organization_type=kind,
                    sector=sector, country=country, **extra)

    organizations = [
        org("bishop-org", "Bernice P. Bishop Museum", "museum", "academia_and_research", "United States",
            historical_name="Bernice P. Bishop Museum", city="Honolulu", state_or_region="Hawaiʻi"),
        org("radcliffe-org", "Radcliffe College", "college", "academia_and_research", "United States",
            organization_id="8b718239-988a-55f0-a231-decd01eb0642", historical_name="Radcliffe College",
            city="Cambridge", state_or_region="Massachusetts"),
        org("bank-org", "Cooperative School at Bank Street", "school", "academia_and_research", "United States",
            historical_name="Cooperative School at Bank Street", city="New York", state_or_region="New York",
            normalization_notes="Period name as given in the 1935 institutional contributor note."),
        org("french-org", "French Army", "armed service", "military", "France",
            organization_id="71c2f723-69fe-5c79-b66a-35a03577d91d", historical_name="French Army",
            aliases=["Armée de terre"],
            normalization_notes="NARA explicitly describes Bessony as detached from the French Army to OSS. This is a military assignment, not civilian employment."),
        org("duus-org", "Bang & Olufsen", "manufacturer", "engineering_science_and_technology", "Denmark",
            historical_name="Bang & Olufsen"),
    ]
    affiliations, claims, people, attempts, decisions = [], [], [], [], []

    def ref(slug, locus=None, support="supports"):
        return dict(source_key=P + slug, locator_override=locus, support_type=support)

    def idx(row, box):
        return ref("index", f"Printed p. 192 row {row}, Box {box}; protected field withheld", "context_only")

    def person(row, pid, name, box, disposition, identity, match, search, reviewed, note, action,
               *, reject=0, **attrs):
        people.append(dict(person_id=pid, research_status=disposition, identity_status=identity, identity_evidence=match,
                           archival_review_priority="high", manual_review_required=disposition != "occupation_only_found",
                           next_action=action, **attrs))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 192/{row}, Box {box}, "{name}": {search}.',
                             query_variant_type="page192_independent_identity_and_occupation_review",
                             started_at=DATE + "T13:27:00-05:00", completed_at=DATE + "T13:32:00-05:00",
                             outcome="source_reviewed", attempt_number=1, sources_reviewed=reviewed,
                             candidate_sources_rejected=reject, rejection_reasons=note if reject else None,
                             research_notes=note, next_action=action, research_agent_version=VERSION))

    def claim(pid, slug, sentence, meaning, match, timing, quality, confidence, publication, refs,
              affiliation=None, kind="identity"):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=affiliation, claim_type=kind,
                           claim_text=sentence, evidence_paraphrase=meaning, match_notes=match,
                           identity_match_assessment=match, temporal_assessment=timing, source_quality=quality,
                           claim_confidence=confidence, publication_status=publication, sources=refs))

    def attach(pid, slug, organization, name, rel, role, start, end, precision, sentence, evidence, match, timing,
               quality, refs, *, identity="high_confidence", confidence="high", publication="published",
               basis="documented_prewar", occupation=None, country=None):
        k = P + slug
        affiliations.append(dict(key=k, person_id=pid, organization_key=P + organization if organization else None,
                                 organization_name_as_found=name, employer_name_status="named" if rel == "employment" else None,
                                 relationship_type=rel, role_title=role, occupation=occupation, start_date=start,
                                 end_date=end, date_precision=precision, country=country,
                                 immediate_pre_oss=False, last_civilian_pre_service=False, pre_oss_temporal_basis=basis,
                                 source_quality=quality, identity_confidence=identity, claim_confidence=confidence,
                                 publication_status=publication, research_notes=timing))
        claim(pid, slug, sentence, evidence, match, timing, quality, confidence, publication, refs, affiliation=k,
              kind="occupation" if rel == "unknown" else "other_pre_oss_affiliation")

    for line in ARMY_ROWS.splitlines():
        row, pid, name, box, cid, date, code, page, work, note = line.split("|")
        match = "The printed name agrees with the dated Army entry on a nonshared protected identifier."
        decisions.append((cid, "accepted", match))
        refs = [idx(row, box), ref("army", f"Army entry dated {date}; protected field withheld"),
                ref("tech", "Record layout: entry date and civilian occupation fields", "context_only")]
        rejected = 0
        if row == "6":
            refs.append(ref("cheyenne", support="context_only"))
            rejected = 1
        if row == "45":
            refs.append(ref("hanson-order", support="context_only"))
            rejected = 1
        if row in {"12", "33"}:
            refs.append(ref("oss-end", support="context_only"))
        if work:
            refs.append(ref("code", f"Physical PDF p. {page}, category {code}"))
            timing = "An Army-entry observation, not a job interval or an OSS transfer date. No first OSS date has been established."
            rel = "student" if work == "student" else "unknown"
            attach(pid, "army-" + row, None, None, rel, work, date, date, "Army-entry observation only",
                   f"The {date} Army entry records the civilian category {work}.", note, match, timing,
                   A, refs, confidence="medium", publication="publish_qualified", basis="temporal_relation_uncertain",
                   occupation=None if rel == "student" else work)
        else:
            timing = "The dated service record supports identity only, not a prior civilian role."
            claim(pid, "army-" + row, f"The index filing links to a dated Army record ({date}).",
                  note, match, timing, A, "high", "published", refs)
        person(row, pid, name, box, "occupation_only_found" if work else "requires_archival_review",
               "high_confidence", match, "official Army record, original name and filing, date and occupation documentation",
               len(refs), note, f"Consult Box {box} for a named employer, pre-service history, and date of first association with OSS.",
               reject=rejected)

    attach(HANDY, "handy-bishop", "bishop-org", "Bernice P. Bishop Museum", "volunteer", "Volunteer associate",
           "1920", "1921", "Expedition years", "Willowdean Chatterson Handy was a volunteer associate on the Marquesas expedition.",
           "The museum bulletin identifies her role and dates the expedition to 1920–1921.", HANDY_MATCH,
           "The dated expedition was prewar. The title is volunteer, and these dates are not an interval of paid employment.",
           B, [idx(1, 310), ref("bishop"), ref("radcliffe", support="context_only")], country="French Polynesia")
    attach(HANDY, "handy-radcliffe", "radcliffe-org", "Radcliffe College", "student", "Student",
           "1915", "1916", "Archival student-file years", "Radcliffe holds a 1915–1916 student file for Willowdean Chatterson.",
           "The student-file finding aid links her birth and later names. It does not say that she earned a degree.", HANDY_MATCH,
           "The dated student file precedes the wartime index; file years are not independently verified attendance endpoints.",
           B, [idx(1, 310), ref("radcliffe")], country="United States")
    attach(HANDY, "handy-bank", "bank-org", "Cooperative School at Bank Street", "student", "Student",
           None, None, "One year, reported by October 1935; exact dates not established",
           "A 1935 Bank Street contributor note identifies Handy as a former student.",
           "The school describes a year of study, not a salaried or teaching appointment.", HANDY_MATCH,
           "The 1935 issue places this period before the war but does not give exact enrollment dates.",
           B, [idx(1, 310), ref("bank"), ref("bishop", support="context_only")], country="United States")
    person(1, HANDY, "Willowdean C. Handy", 310, "occupation_only_found", "high_confidence", HANDY_MATCH,
           "distinctive name, museum fieldwork bulletin, Radcliffe and Bank Street files, regents list and historical society resolution",
           6, "The 1943 regents roster gives no month or day; no pre-OSS appointment date is inferred. The society dates its "
           "librarian appointment to 1950. Neither is inserted as an immediate predecessor or a prior paid job.",
           "Consult Box 310 and territorial appointment records to date OSS entry and the university regency; verify any salaried work.",
           reject=1, name_variants=["Willowdean Chatterson Handy", "Willowdean Chatterson", "Willowdean Handy"])

    attach(HANETON, "hanneton-artillery", "french-org", "Armée française", "military_assignment", "Career artillery officer",
           None, None, "Prewar service; exact commission and end dates not established",
           "Pierre Hanneton served as a French career artillery officer before the war.",
           "The biographical account identifies prewar artillery service, and the Fondation separately identifies him "
           "as a lieutenant colonel in colonial artillery during the war.", HANETON_MATCH,
           "The prewar artillery career is earlier military service. The sources do not establish the exact earlier unit "
           "or a transfer to OSS. Do not treat his wartime lieutenant-colonel rank as his prewar rank.",
           C, [idx(2, 310), ref("french-biography"), ref("french-history", support="context_only"),
               ref("french-shd", support="context_only")], country="France")
    person(2, HANETON, "Pierre Haneton", 310, "occupation_only_found", "high_confidence", HANETON_MATCH,
           "one- and two-n variants; French artillery history, defense archive index and career account",
           4, "The same rank and nationality support the spelling bridge. No civilian employment or direct OSS transfer is shown.",
           "Consult Box 310 and SHD GR 16 P 285233 to establish initial postings and exact liaison with OSS.",
           name_variants=["Pierre Hanneton"], personnel_category="foreign_or_allied_military_personnel",
           commissioned_officer=True, allied_or_foreign_personnel=True)

    attach(DUUS, "duus-engineering", "duus-org", "Bang & Olufsen", "employment", "Engineer; later chief engineer",
           "1932", None, "Hiring year given; promotion and end dates not established",
           "Lorens Arne Duus-Hansen joined Bang & Olufsen in 1932 and went on to become chief engineer.",
           "Hæstrup dates the hire after technical qualification in 1932. Holbraad describes Duus Hansen "
           "as Bang & Olufsen’s chief engineer early in the occupation.", DUUS_MATCH,
           "The hiring predates the war. The date he left, his final civilian role before military service, "
           "and any immediate OSS relationship are not established.",
           C, [idx(31, 312), ref("gazette", support="context_only"), ref("duus-lex"), ref("duus-ucl"),
               ref("duus-museum", support="context_only")], occupation="Radio engineer", country="Denmark")
    person(31, DUUS, "Duus Hansen", 312, "documented_prewar_employer_found", "high_confidence", DUUS_MATCH,
           "British Army gazette, Danish biography, museum identity entry and scholarly employment history",
           5, "The distinctive name with matching rank and British Army context identifies Lorens Arne, rather than "
           "another member of the Duus Hansen family. The gazette is later corroboration, not an assignment or transfer date.",
           "Check Box 312 and early military appointment papers for the timing and nature of any OSS affiliation.",
           name_variants=["Lorens Arne Duus-Hansen", "Lorens Arne Duus Hansen"],
           personnel_category="foreign_or_allied_military_personnel", commissioned_officer=True, allied_or_foreign_personnel=True)

    claim(KNUT, "knut-identity", "Norwegian sources identify Knut Lier-Hansen in wartime resistance records.",
          "A wartime account and a museum use the exact unusual name with or without a hyphen. The index retains its original abbreviation.",
          KNUT_MATCH, "These sources are wartime identity evidence. They do not establish a dated prewar job or a first OSS assignment.",
          B, "high", "published", [idx(36, 312), ref("knut"), ref("norway-museum")])
    person(36, KNUT, "Knut Lier Hansen", 312, "requires_archival_review", "high_confidence", KNUT_MATCH,
           "Norwegian records and museum, hyphenated and unhyphenated versions, and employer terms in Norwegian",
           3, "Norsk Hydro remains a lead only: accounts of wartime activity and undated employment do not establish a prior job.",
           "Consult Box 312 and dated Norsk Hydro personnel or local labor records; do not infer a job from wartime context.",
           name_variants=["Knut Lier-Hansen"], reject=1)

    for row, pid in zip((37, 38), PALMERS, strict=True):
        claim(pid, f"palmer-{row}", "Page 192 contains two first-lieutenant filings for Palmer L. Hansen.",
              PALMER_MATCH, PALMER_MATCH, "No dated pre-OSS employer has been established for this filing.",
              A, "medium", "publish_qualified", [ref("index", "Printed p. 192, rows 37–38, Box 312; separate filings", "context_only"),
                                                  ref("palmer", support="context_only")])
        person(row, pid, "Palmer L. Hansen", 312, "needs_identity_review", "ambiguous", PALMER_MATCH,
               "paired original filings, rank and protected-field comparison, plus surveyor and military namesake search",
               2, "The listed postwar occupational registration does not demonstrate prior work. Preserve both printed filings.",
               "Compare both Box 312 folders and a military register before linking either filing to a dated employer or to each other.",
               reject=1)
    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    data, decisions = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, REVIEWER, 1) for cid, decision, note in decisions)
