"""Rebuild the 45 reviewed page-158 outcomes after the independent Fujii checkpoint."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1068_opening_bundle import build_bundle as fujii_opening

OUTPUT = ROOT / "research/evidence-page158-fugett-fusco-review_batch-1068_2026-11-29.json"
P = "b1068p158-"
C = "C_reputable_contemporary_or_scholarly"
COHORT = """1|fb491e5b-ceff-5e99-a7b6-35f82dcc4fd3|Wendell G Fugett|254
2|a044d219-cd45-5355-97c9-9ab2cb92c0ba|Donald J Fugitt|254
3|af5b3f2d-1bf8-5294-a738-f44350a462dc|Masuji Fuji|255
5|f4f080dd-316d-5242-afa6-8e73c3f15677|George Fujimoto|255
6|7687a39c-5d3a-5ba1-931b-ad45f546ce67|Hajime Fujishige|255
7|d2a3afc7-f0dc-54de-9b71-3f64b859df8b|Helen A Fujishige|255
8|269219bc-2d1d-5d86-82b1-fb193ab1f499|Yoshito Fujji|255
9|203853c2-c1e0-5eb8-901d-84b6afb24c13|John Fukushima|255
10|2fc5d282-c7a3-5264-902b-3d2e7af06d23|Robert A Fulcher|255
11|11d9fade-df10-59e3-b84e-5995927db15a|Arthur J Fuld|255
12|11e926d1-37a4-50df-94eb-f69bad2e4dab|Anne H Fuler|255
13|7c2d30cc-2f17-5f46-b618-e72679f27749|Hunter L Fulford|255
14|6cc3496a-a01e-5d13-914c-f47bd1a6aeff|Helen P Fulghum|255
15|3acff518-e1c5-5381-ac7f-6df8d274bc39|Joseph J Fulginiti|255
16|46dc6fe1-7452-5c59-bf96-3ff47e99a949|Albert Fuller|255
17|49ae4dba-bdf3-5079-b726-8f17bb4ae53f|Earl Fuller|255
18|18e74e38-33d7-5be5-b35d-5d4c2337c22d|Howard B Fuller|255
19|5670e329-71ed-5928-a3f3-8732ea86d4ff|Jeffrey E Fuller|255
20|bc867fc2-1980-5756-b2f1-16cb75e9f928|Richard E Fuller|255
21|e89e4bd1-1137-5136-b7dd-19e28b128312|Theo A Fuller|255
22|7b665f19-54d9-5190-af70-4cbdf1a65306|Virginia W Fuller|255
23|812872fe-5639-5ac0-bd27-0c888079cb94|William E Fuller Jr.|255
24|8010a997-b53b-54ab-999e-08a752f2e7e4|Donald W Fulton|255
25|410418a8-391a-52c5-a25b-884bc7fb116a|Florence C Fulton|255
26|2fe6fc5c-3ae1-5d63-9637-b5fb46120d03|Mary H Fulton|255
27|fd405e10-35bf-52c1-b01c-c56ce47d8ea9|Harry T Fultz|255
28|2cc588b4-66d3-5c91-ba3c-bb7126debff0|Garry G Funari|255
29|4012215e-9097-54c5-af96-2379fcd88271|William L Funck|256
30|00335a8f-fb8a-5ff1-9be6-80477eda9c8c|Saverio Funicello|256
31|e01fe32a-55a6-5283-85d7-3fcdf5b7e978|Eleanor Funk|256
32|45f5cf1e-513d-50e4-bd6e-6b79d2f8f4f2|Harry C Funk|256
33|f62ae743-6686-5eb7-a7d7-d76bba94da93|Robert A Funk|256
34|968c46cd-4c80-5e90-9ebd-212ee53cad6b|David E Funkhouser|256
35|aa111fc9-220c-50ff-8657-3ba2b7eefd27|Elmer L Funkhouser|256
36|7021ab52-73d2-5c3c-afe9-9e94cc0ecacc|C A Fuqua|256
37|0d4f71e2-9286-5bb0-a825-80a9e1b73bf3|George Furiya|256
38|ca9c5f6c-0d45-59a3-92a2-5a64ce2210ad|Phyllis M Furman|256
39|5ab128bc-790b-587f-8618-79825daeccc4|Garry G Furnari|256
40|d09cb7f2-a8de-570c-9675-119fa2088bae|Robert D Furnish|256
41|7cf672f9-d0d5-529f-ba13-618d6473fe8a|Norman Furniss|256
42|de0ae782-9d34-5ee2-9110-54eaffb09e38|Joseph B Furr|256
43|ff0207ed-ce82-5463-98d5-0195a0aabdb2|Clifford A Furst|256
44|ced7914b-1cb7-5acd-9cfa-a808d1948d20|Frank H Fus|256
45|7805c981-5960-54b2-a6a2-d08692684b58|Felice F Fusco|256
46|d0ed73d3-6766-5916-b68c-629af4aa1ce9|Jack P Fusco|256"""
ROWS = {int(row): (pid, name, box) for row, pid, name, box in
        (line.split("|") for line in COHORT.splitlines())}
ARMY = {
    2: ("1941-07-08", "175", "salesperson", 171),
    11: ("1942-12-04", "097", "manager or official, not elsewhere classified", 171),
    15: ("1942-12-02", "736", "chauffeur or bus, taxi, truck, or tractor driver", 174),
    18: ("1942-04-06", "097", "manager or official, not elsewhere classified", 171),
    33: ("1944-01-17", "992", "student", 304),
    35: ("1943-01-01", "736", "chauffeur or bus, taxi, truck, or tractor driver", 174),
    36: ("1941-04-16", "855", "petroleum-refining occupation", 173),
    44: ("1942-02-03", "727", "construction or maintenance painter", 174),
    45: ("1943-04-09", "056", "photographer", 171),
}
UNCERTAIN = {1, 3, 5, 7, 8, 9, 12, 14, 16, 19, 20, 22, 23, 24, 25, 26, 28, 29, 31, 32, 37, 38, 39, 40, 41, 46}
PENDING_CANDIDATES = {1, 23, 28, 39, 42, 46}
VARIANTS = {1: "Wendall G Fugett", 3: "Masuji Fujii", 8: "Yoshito Fujii", 12: "Anne H Fuller",
            15: "Joseph Fulginiti", 23: "William E Fuller", 28: "Garry G Furnari", 36: "C. A. Fuqua",
            37: "George Furuya", 39: "Garry G Funari", 46: "Jack P Fuscoe"}
NOTES = {
    1: "The Army given name Wendall differs from printed Wendell. The nonshared identifier makes this a plausible spelling bridge, not an accepted employment observation.",
    2: "Smithsonian certificate 2007.3037.01 names the exact uncommon full initials and surname. It anchors OSS identity; the 1941 Army entry names a sales category but no employer. Donald T. Fugitt is a different wartime lead.",
    3: "The April 1945 order uses Masuji Fujii, not the single-i index spelling. A 1943 Topaz paper and Berkeley institutional biography are promising, but do not close the identity chain to the OSS order or date a final paid role.",
    5: "UC Riverside corroborates the same-name oral-history narrator's military translation and family farming, but provides no bridge between that narrator and this OSS index row.",
    6: "No independent wartime identity and dated employer bridge was established. Do not substitute later same-name notices or infer work from nearby Japanese names.",
    7: "Keep the A initial and distinguish Helen from the separate Hajime entry. No relative's employment or later namesake is assigned.",
    8: "The source image prints Fujji. A closely spelled Minidoka council chair appears in contemporary material, but no independent link identifies him as this OSS subject.",
    9: "Same-name discovery in Japanese American collections has no corroborating link to this OSS row. Language, nationality and employment are not inferred from the name.",
    10: "The printed sergeant grade locates the service pathway but does not identify a branch or civilian job without another record.",
    11: "The Army field gives a broad residual manager or official category; it does not identify a business, office or job title.",
    12: "The original prints Fuler. Fuller is a search alias only. Neither spelling linked a dated civilian organization to this row.",
    13: "Use the complete given name plus L initial when requesting personnel records. Discovery did not identify a reliable dated workplace.",
    14: "The P initial matters in same-name searches. No wartime source corroborates an identified employer from open results.",
    15: "The printed line has a visual gap in the surname, but the joined parsed spelling agrees with the nonshared Army observation. The grouped driver code supplies no vehicle or carrier.",
    16: "The printed technical sergeant grade is not a civilian technical occupation. No same-name military or civil record was promoted without a second discriminator.",
    17: "Two studies by David Mota Zurdo identify an Earl Fuller in the wartime OSS Bilbao assignment. Oil Mission context during OSS is not proof of pre-OSS petroleum employment, and a second index-linked discriminator is still needed.",
    18: "The Army date fixes a broad managerial category, not a named business, job start or OSS transfer.",
    19: "A later name in the civil-rights records does not establish the wartime subject or a prewar job. Require an independent identifier.",
    20: "The E initial alone is not enough to attach common-name military and professional results; retain the indexed profile as a separate case.",
    21: "The indexed major grade supplies a service clue, not pre-OSS occupation. Require a dated unit or personnel order before assigning a predecessor.",
    22: "Keep the W initial and omit uncorroborated same-name jobs and postwar records.",
    23: "The Army record has FUJLER and an unclear suffix where the index prints Fuller, Jr. Identifier agreement alone does not settle those differences.",
    24: "Do not conflate the W-initial row with multiple Donald Fulton service and civil leads without corroboration.",
    25: "Retain the C initial; no independently anchored early employer emerged from same-name and directory discovery.",
    26: "Keep the H initial and do not copy a name-only civilian job or other Fulton evidence to this record.",
    27: "A federal report and the school's history establish the vocational-school directorship. The American Red Cross affiliation is separate. A 1945 State appointment follows OSS rather than preceding it.",
    28: "The shared Army identifier and Furnari spelling are a possible bridge to row 39, but the separate index boxes and absence of a rank here require file comparison.",
    29: "Preserve Funck rather than changing the surname to Funk. The L initial and exact indexed spelling yielded no independently corroborated job.",
    30: "Stamford's service roll records a Saverio also called Salvatore Funicello in the Army. The roll alone does not identify an earlier job or definitively connect this OSS entry to the local serviceman.",
    31: "For an index row without a middle initial, require a second clue before attaching a same-name workplace or institution.",
    32: "The C distinguishes this entry from other Harry and Robert Funk leads. Exact name and official-domain discovery did not corroborate a pre-OSS workplace.",
    33: "The Army field is the student category on entry. It does not identify the school, degree or term.",
    34: "Keep the E initial and distinct given name. The public naming clues do not connect a pre-OSS employer to the Box 256 record.",
    35: "Army evidence is the grouped civilian driver occupation. It does not name a company or establish which type of vehicle.",
    36: "The matched 1941 Army record gives petroleum refining. A 1940 court opinion names an Artie Fuqua employed by Howard County Refining Co., but does not tie that name to C. A. A 1983 C. A. Fuqua notice describes a long Sun Oil career without a hire date; neither firm is assigned before OSS.",
    37: "Furuya is a discovery alias only. A same-name commercial record does not establish the wartime identity or an employer before OSS.",
    38: "The M initial is preserved. Dated civilian employment could not be tied to this distinct wartime entry; do not infer from another Furman's biography.",
    39: "The Army name agrees with Furnari but its identifier is also printed for the separate Funari row. Keep both profiles and withhold the code until the original boxes are compared.",
    40: "Preserve the D initial and distinguish Furnish from Furniss. No dated organization or identity bridge was established.",
    41: "The special spelling does not itself identify a common-name civil or Commonwealth military result. Do not copy evidence from Furnish.",
    42: "The protected identifier points to Joseph S. Furr rather than the printed Joseph B. Furr. Withhold the Army occupation and compare the original file.",
    43: "The indexed middle initial helps distinguish the record; no dated civil role with a corroborating service identifier emerged.",
    44: "The code gives a broad construction or maintenance painting occupation, not an employer, project, or separate artistic career.",
    45: "The Army code supports a photography occupation only; no studio, type of photography, or military assignment is inferred.",
    46: "Fuscoe in the Army entry and Fusco in the original may be a variant, but no independent source corroborates the equivalence. Withhold the occupational code.",
}

EXTRA_SOURCES = [
    (2, "smithsonian", "https://americanhistory.si.edu/collections/object/nmah_1322806",
     "Office of Strategic Services certificate", "Office of Strategic Services",
     "Smithsonian National Museum of American History", "World War II",
     "Object 2007.3037.01, recipient Donald J. Fugitt", A),
    (3, "topaz", "https://tile.loc.gov/storage-services/service/sgp/sgpbatches/batch_dlc_dupontcircle_ver01/data/2010218508/00237288750/1943060601/1720.pdf",
     "Know Your Members", None, "Bussei Life; Library of Congress", "1943-06-06",
     "p. 3, membership sketch of Masuji Fujii; only a candidate for the indexed spelling", C),
    (3, "berkeley", "https://www.oakland-fukuoka.org/home/about-us/history",
     "History: Past Presidents", None, "Oakland Fukuoka Sister City Association", None,
     "1969–1971 entry; earlier Berkeley education and subsequent civic affiliations", B),
    (5, "ucr", "https://asianamericanriverside.ucr.edu/NotableAsianAmericans/Japanese/Fujimoto/index.html",
     "George Fujimoto", None, "University of California, Riverside, Asian American Riverside", None,
     "Oral-history guide; same-name narrator describes the prewar family farm and Military Intelligence Service", B),
    (8, "minidoka", "https://digicoll.lib.berkeley.edu/record/176018/files/cubanc_35_1_00258335ta.pdf",
     "Minutes of the WRA cooperative and council conference", None, "The Bancroft Library, University of California, Berkeley",
     None, "Minidoka participants list, Yoshito Fujii; no independent OSS identity", A),
    (17, "basque-study", "https://www.revistaaportes.com/index.php/aportes/article/download/905/485/2509",
     "El Servicio Vasco de Información y la Office of Strategic Services en la frontera hispanofrancesa: de la Red Medusa a la Operación Safehaven (1942-1945)",
     "David Mota Zurdo", "Aportes", "2025", "No. 118, pp. 174–175, names Earl Fuller in OSS at Bilbao", C),
    (17, "basque-airedale", "https://dialnet.unirioja.es/descarga/articulo/6006010.pdf",
     "La fallida Operación Airedale. La OSS y el Servicio Vasco de Información contra la Alemania nazi",
     "David Mota Zurdo", "Revista Historia Autónoma", "2017", "No. 10, p. 154, Earl Fuller in wartime OSS context", C),
    (27, "fultz-school", "https://harryfultz.edu.al/historiku/",
     "Historiku", "Instituti Harry Fultz", "Instituti Harry Fultz", None,
     "Albanian-language institutional history, original vocational school, recruiting background and 1922–1933 directorship", B),
    (27, "fultz-report", "https://www.govinfo.gov/content/pkg/SERIALSET-09023_00_00-002-0616-0000/pdf/SERIALSET-09023_00_00-002-0616-0000.pdf",
     "Report of Foreign Service Buildings Commission", "Foreign Service Buildings Commission", "United States Congress",
     "1929-01-28", "Tirana, Albania section; Fultz named as supervisor of the Albanian Vocational School, of the American Red Cross", A),
    (27, "fultz-state", "https://history.state.gov/historicaldocuments/frus1945v04/d1",
     "The Acting Secretary of State to the Appointed Representative in Albania (Jacobs)",
     "United States Department of State", "Office of the Historian, Foreign Relations of the United States", "1945",
     "Document 1 and note 2, Harry T. Fultz's OSS role before the State payroll transfer in 1945", A),
    (27, "fultz-lucas", "https://akad.gov.al/wp-content/uploads/2024/02/2014Studia-Albanica2.pdf",
     "The OSS, Tom Stefan and World War II Albania", "Peter Lucas", "Studia Albanica, Academy of Sciences of Albania", "2014",
     "p. 47, directorship before 1933 departure and interval to OSS recruitment", C),
    (30, "stamford", "https://stamfordhistory.org/marcus-research-library/stamfords-world-war-ii-service-roll/ww-ii-f/",
     "Stamford's World War II Service Roll – F", "City of Stamford", "Stamford History Center", None,
     "Alphabetical Funicello entry; aliases and Army service only, residential data omitted", B),
    (36, "fuqua-court", "https://law.justia.com/cases/federal/district-courts/FSupp/33/90/1735511/",
     "Reeves v. Howard County Refining Co., 33 F. Supp. 90", "U.S. District Court for the Northern District of Texas",
     "Federal Supplement, opinion reproduced by Justia", "1940",
     "Findings of fact, Artie Fuqua's refinery work; no explicit match to the indexed initials", A),
    (36, "fuqua-news", "https://newspapers.swco.ttu.edu/server/api/core/bitstreams/0aeac584-4daf-45b5-bf1a-fced511348ce/content",
     "C.A. Fuqua", None, "Big Spring Herald; Texas Tech University Libraries, Southwest Collection",
     "1983-05-16", "Obituary column; name, 1919 birth, Army veteran and later Sun Oil career, no date of hire", C),
]
ORGS = [
    dict(key="albanian-school", canonical_name="Albanian Vocational School", historical_name="Albanian Vocational School",
         aliases=["Tirana Technical School", "Shkolla Teknike e Tiranës", "Shkolla Profesionale Shqiptare"],
         organization_type="technical and vocational school", sector="academia_and_research", city="Tirana", country="Albania",
         active_dates="1921–1933 (American-supported period)",
         normalization_notes="Historical institution only. The modern institute documents the continuity of its educational tradition, not unchanged legal administration."),
    dict(key="red-cross", organization_id="08dc57ba-b5cb-549c-99cd-5e0ced0edb1e", canonical_name="American Red Cross",
         historical_name="American Red Cross", aliases=["American National Red Cross", "Red Cross"],
         organization_type="humanitarian nonprofit", sector="labor_nonprofit_and_religion", city="Washington",
         state_or_region="District of Columbia", country="United States",
         normalization_notes="The historical name is preserved. A documented role does not establish whether the relationship was paid employment or volunteer service."),
    dict(key="uchicago", organization_id="f2c878b0-ee44-573d-ab30-7e4282bc85e5", canonical_name="University of Chicago",
         historical_name="University of Chicago", aliases=["The University of Chicago"], organization_type="university",
         sector="academia_and_research", city="Chicago", state_or_region="Illinois", country="United States",
         normalization_notes="Reuses the reviewed canonical university; student status is not employment."),
]
FULTZ = ("The government report and the 1945 State Department record use the exact Harry T. Fultz name. "
         "The school history expands it to Harry Trevlin Fultz and the Albania study links the prewar directorship to later OSS recruitment.")
EARL = ("The indexed name agrees with the name in two studies about OSS service in Bilbao, both by the same author. "
        "The indexed entry does not state an assignment, middle name or another discriminator, so the link remains probable.")
PUBLIC_ACTION = {
    2: "Compare Box 254 to the Smithsonian certificate and obtain a dated record naming the employer for the Army sales category.",
    3: "Compare Box 255 and the corrected OSS order to check the spelling variant before assigning any earlier affiliation.",
    5: "Compare Box 255 to an independent wartime record; no prior job can be assigned from a same-name oral history alone.",
    8: "Verify the spelling and identity in Box 255 before assigning any affiliation.",
    30: "Compare the local service roll with Box 256 and find a dated record of earlier work.",
    36: "Check the Box 256 personnel file and dated employer records for a match to the petroleum-refining occupation. No company is established.",
}


def ref(key, locator=None, context=False):
    return dict(source_key=P + key, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    result = [dict(base, key=P + key, locator=locator, access_date="2026-11-29")
              for base, key, locator in zip(official_sources(), ("index", "army", "tech", "codes"), (
                  "PDF p. 158, rows 1–46; row order and spellings checked visually",
                  "ASNEF.FIN.DAT, row-specific candidate comparison; protected identifiers withheld",
                  "Physical pp. 44–46; field layout, dates and enlistment versus reserve record formats",
                  "Code 72, physical p. 56; occupational table physical pp. 171, 173–174 and 304",
              ), strict=True)]
    result[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 254–256", rights_notes="Protected identifiers withheld.")
    order = next(s for s in fujii_opening()["sources"] if s["key"].endswith("-order"))
    result.append(dict(order, key=P + "order", locator="Corrected 30 April 1945 order, paragraph 1, separately named civilian employees"))
    return result + [dict(source(P + key, *vals), access_date="2026-11-29") for _, key, *vals in EXTRA_SOURCES]


def army_observation(row, index, match):
    pid, _, _ = ROWS[row]
    when, code, label, page = ARMY[row]
    student = code == "992"
    key = f"{P}{row}-army"
    timing = "The date is the Army-entry observation; exact civilian tenure and the sequence to OSS are not established."
    aff = dict(key=key, person_id=pid, role_title=label, occupation=None if student else label,
               relationship_type="student" if student else "unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    claim = dict(key=key, person_id=pid, affiliation_key=key,
                 claim_type="other_pre_oss_affiliation" if student else "occupation",
                 claim_text=f"The Army entry dated {when} records the civilian category {label}; no {'school' if student else 'employer'} is named.",
                 evidence_paraphrase=f"The civilian field contains {code}, mapped to this category by the checked NARA code list.",
                 identity_match_assessment=match, temporal_assessment=timing,
                 match_notes="The category does not establish an employer, institution, or exact job within the group.",
                 source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
                 sources=[index, ref("army", f"Army entry dated {when}; identifier withheld"), ref("tech", context=True),
                          ref("codes", f"Physical p. {page}, civilian occupation code {code}")])
    return aff, claim


def fultz_affiliations(index):
    pid = ROWS[27][0]
    rows = [
        ("albanian-school", "Albanian Vocational School", "director", "employment", "1922-10", "1933",
         "Tirana", None, "Albania", A, "high",
         "Harry T. Fultz directed the Albanian Vocational School in Tirana from 1922 until 1933.",
         "The federal report names him as school supervisor and the school's history dates his 1922 arrival and directorship through 1933.",
         "The historical workplace is established. The exact payroll arrangement and the position he held immediately before OSS are not.",
         ["fultz-report", "fultz-school", "fultz-lucas"]),
        ("red-cross", "American Red Cross", "vocational-education affiliation", "professional_affiliation", None, None,
         "Tirana", None, "Albania", A, "high",
         "The Foreign Service Buildings Commission identified Fultz with the American Red Cross while he supervised the Tirana vocational school.",
         "The report names Fultz and the American Red Cross together; the institute identifies the Junior Red Cross as founder of the school.",
         "Attested in the 1929 report. The prior organizational role does not establish who paid him or an employment contract.",
         ["fultz-report", "fultz-school"]),
        ("uchicago", "Universitetin e Çikagos", "mechanical arts teacher", "employment", None, None,
         "Chicago", "Illinois", "United States", B, "medium",
         "The Tirana institute's history identifies Fultz as teaching mechanical arts at the University of Chicago before his 1922 move.",
         "The school's historical account describes his American teaching background as part of his selection for director.",
         "Before October 1922 in this account. No original appointment dates, departmental title, or payroll entry have been verified.",
         ["fultz-school"]),
    ]
    outputs = []
    for org, raw, role, rel, start, end, city, region, country, quality, conf, statement, paraphrase, time, citations in rows:
        key = P + "fultz-" + org
        publication = "published" if conf == "high" else "publish_qualified"
        aff = dict(key=key, person_id=pid, organization_key=org, organization_name_as_found=raw,
                   role_title=role, relationship_type=rel, start_date=start, end_date=end,
                   date_precision="Dates or relative chronology in the cited records", city=city, state_or_region=region,
                   country=country, pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                   source_quality=quality, claim_confidence=conf, publication_status=publication, research_notes=time)
        claim = dict(key=key, person_id=pid, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                     claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=FULTZ,
                     temporal_assessment=time, source_quality=quality, claim_confidence=conf,
                     publication_status=publication, match_notes=FULTZ,
                     sources=[index, ref("fultz-state", context=True)] + [ref(c) for c in citations])
        outputs.append((aff, claim))
    return outputs


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    external = {}
    for row, key, *_, quality in EXTRA_SOURCES:
        external.setdefault(row, []).append((key, quality))
    external[3].append(("order", A))
    for row, (pid, name, box) in ROWS.items():
        index = ref("index", f"PDF p. 158, row {row}, Box {box}; protected identifier withheld", True)
        identity = "ambiguous" if row in UNCERTAIN else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        match, reject, aliases = None, None, None
        count = 1 + len(external.get(row, ()))
        if row in ARMY:
            match = "The index and official Army record agree in the recorded name and nonshared protected identifier."
            identity, status = "high_confidence", "requires_archival_review" if row == 33 else "occupation_only_found"
            aff, claim = army_observation(row, index, match)
            affiliations.append(aff)
            claims.append(claim)
            count += 3
        if row in PENDING_CANDIDATES:
            match = reject = NOTES[row]
            count += 1
        if row == 42:
            identity, status = "conflicting", "conflicting_sources"
        if row in {2, 17}:
            match = (match + " Smithsonian item 2007.3037.01 independently names the same OSS recipient."
                     if row == 2 else EARL)
            identity = "high_confidence" if row == 2 else "probable"
            if row == 17:
                status = "needs_identity_review"
            keys, quality, statement = (("smithsonian",), A, "A Smithsonian-held OSS certificate names Donald J. Fugitt as its recipient.") if row == 2 else (
                ("basque-study", "basque-airedale"), C, "Published archival research names an Earl Fuller in the wartime OSS assignment at Bilbao; the index linkage remains qualified.")
            claims.append(dict(key=f"{P}{row}-identity", person_id=pid, claim_type="identity", claim_text=statement,
                               evidence_paraphrase=statement, identity_match_assessment=match,
                               temporal_assessment="Wartime evidence supports identity but does not establish a previous employer.",
                               source_quality=quality, claim_confidence="high" if row == 2 else "medium",
                               publication_status="published" if row == 2 else "publish_qualified",
                               match_notes=match, sources=[index] + [ref(k) for k in keys]))
        if row == 27:
            match, identity, status = FULTZ, "high_confidence", "documented_prewar_employer_found"
            aliases = ["Harry Trevlin Fultz"]
            for aff, claim in fultz_affiliations(index):
                affiliations.append(aff)
                claims.append(claim)
        if row in {3, 5, 8, 30, 36}:
            reject = NOTES[row]
            claims.append(dict(key=f"{P}{row}-withheld", person_id=pid, claim_type="identity" if row != 36 else "other_pre_oss_affiliation",
                               claim_text="The cited leads remain below the publication threshold for this indexed person or employment chronology.",
                               evidence_paraphrase=reject, identity_match_assessment="The leads lack the required indexed identity or temporal bridge.",
                               temporal_assessment="No immediate pre-OSS affiliation or dated employer is assigned from these leads.",
                               source_quality=external[row][0][1], claim_confidence="low", publication_status="withheld_low_confidence",
                               match_notes=reject, sources=[index] + [ref(key) for key, _ in external[row]]))
        if row == 3:
            identity = "probable"
            match = "The unusual given name and closely matching surname in two OSS sources support a probable variant, not a proven link."
        action = PUBLIC_ACTION.get(row) or (
            f"Examine Box {box} for an earlier employer, role, or dated assignment and the identifiers needed to establish the match. {NOTES[row]}"
        )
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, name_variants=aliases,
                            research_status=status, manual_review_required=identity != "high_confidence",
                            archival_review_priority="critical" if row in UNCERTAIN or row == 42 else "high", next_action=action))
        variant = f' Alias searched for discovery only: "{VARIANTS[row]}".' if row in VARIANTS else ""
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'PDF p. 158 row {row}, Box {box}: "{name}" with OSS/Office of Strategic Services, '
                                         f'wartime, occupation and employment; searched archives.gov, CIA Reading Room, LoC and Densho domains.{variant}'),
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T00:36:00-05:00", completed_at="2026-11-29T00:44:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(reject is not None),
                             rejection_reasons=reject, research_notes=NOTES[row] + " Search listings alone are not evidence of employment.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1068-page158-v1"))
    return dict(bundle_version="batch-1068-page158-v1", reviewer="Before OSS page 158 records review",
                sources=sources(), organizations=ORGS, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
