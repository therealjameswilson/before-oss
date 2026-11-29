"""Reviewed follow-through for page 166; no remote calls during reproduction."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

P = "b1076-p166-"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
DATE = "2026-11-29"
OUTPUT = ROOT / "research/evidence-page166-georgiades-getz-review_batch-1076_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1076.csv"
DATA = """1|a5a64c73-c000-54d1-b801-d24d0e547b60|Alex Georgiades|268|O|The nonshared Army match gives Alex M. and a general managers or officials category. It does not prove that the adjacent first lieutenant is the same person or identify a business.
2|c8757f7f-ce14-5ddf-8d37-8e0693884be8|Alexander M Georgiades|268|A|A wartime roster agrees on name, initial and first-lieutenant rank. The 1945 report gives the same full name. The Greek Army volunteer passage in the dissertation concerns Rodney Young, not Georgiades; no earlier employer is assigned.
3|c784ed1a-2ef9-558e-9472-b34d1a815fba|Demosthenes Georgiades|268|I|The Army field matches a similar given name, Demosthenis. A public same-name law-practice result is not period evidence or corroboration. Keep the Army cook category private pending identity review.
4|85265620-3339-538d-bfc5-a5cac533a698|Isisdoros Georgitsis|268|C|The original index prints Isisdoros; the Army file uses Isidoros and shares a protected field with the separate Ray Georges filing. A draft-card search index suggests an alias but the original image has not been verified. No merger or occupation is authorized.
5|33eef78b-721a-5209-aba3-24f9deecf2f1|Charles H Gerard|268|I|Results under Charles Gerard span multiple men. The H initial and box are not matched by an independent prewar employer or military source.
6|eca59f1d-bc6c-5ffe-b746-1b1a66f516b3|Dominick Gerard|268|I|Dominic and Dominick are search variants only. Neither general Italian-American wartime history nor a namesake result identifies this personnel file or a dated occupation.
7|7321937f-ef74-5059-a36a-d0f079d155f0|George Gerbel|268|I|The nonshared Army match reads George Gergel. That spelling differs from original Gerbel; Austrian wartime scholarship and variant-name results do not independently cross-reference the names.
8|85adb9e3-ccf7-504e-9633-b8fb25009634|Henri Gerber|268|I|French wartime listings supply a possible Gerber lead; the rank and individual file have not been cross-checked against an order. No Allied unit is assigned from S/Lt alone.
11|92f8a437-af91-5c7b-a0a5-6368d10ef3db|Pieter R Gerbrands|268|A|Dutch government history documents Pieter Roelof Gerbrands's Bureau Inlichtingen service by March 1943. The distinctive name and middle initial make a plausible match, but there is no independent rank or personnel crosswalk and no demonstrated chronology relative to OSS.
12|8a16bf0c-ae6c-59e5-855d-a9ced86e9db0|Anthony S Gerchman|268|I|The Anthony Stanley Gerchman obituary is a name lead; the age and later career there do not link that person to this OSS filing. There are other same-surname military records.
13|a48ab5c1-2ccb-5efa-a4d1-8a7e31ce434d|Fred Gercke|268|I|The captain-grade Fred Gercke and Fred Gerke filings are independently printed. Neither the similar spelling nor the shared rank and box is a folder-level cross-reference.
14|615333f7-2b8e-5c2e-a220-e5742537afb6|George J Gercke|268|I|Wartime and obituary results did not corroborate a George J. occupation or establish a connection to the Fred Gercke or Gerke records.
15|71563083-d102-555a-9d34-712bb0025d8f|John H Gerdes|268|I|John Gerdes results include military namesakes. Without the H initial plus a corroborating item-level identifier, no individual assignment or employer is established.
16|3fccfe9d-4564-5230-8eb4-fa1cdb13fa32|James P Gerety|268|I|Searches yielded similar Gerety or Geraghty names and no independent bridge from the P initial to a wartime or earlier workplace record.
17|c67903d5-10e9-5cf7-ac15-8df72d45b314|Thomas O Gerginske|268|C|The protected Army field links to a wholly different name. No source resolves the conflict; the matched person’s Army category is not assigned to Gerginske.
18|3f59c4da-6253-54b5-b9c8-cf24894de488|William A Gerhard|268|O|The date and codebook support student status recorded at Army entry. That entry does not identify a school, an employer or a previous posting.
19|3dc9d83b-710e-5171-b8b0-00748ab920b7|Ethel L Gerhardt|268|I|The L initial was retained during wartime and occupation discovery. No credible record independently connects a same-name profile to this personnel filing.
20|dcd0bf63-3363-59af-9c42-3cd20cd69269|Ervin F Gerk|268|I|Ervin and Irving variants and similar Gerke names are leads only. No corroborated employer or assignment matches the F initial and indexed person.
21|f1a584ae-1ec2-504c-b0d8-931fd66783f8|Fred Gerke|268|I|The archival comparison requires both captain files. The spelling Fred Gercke cannot be silently adopted and no biography has been transferred from that entry.
22|93ce6c33-6428-5a77-96e2-7ddf38ac2bdf|William E Gerke Jr.|268|I|The E initial and Junior suffix are both in the printed row. Results without them do not identify the indexed person and no military or civilian role was imported.
23|eaff54b9-9f10-5e48-9346-3e41070bec69|Arch C Gerlach|269|A|The institute memorial and geography association identify an unusual full name and wartime OSS cartography. They support 1933 and 1935 student affiliations; the 1943 doctorate's sequence is unproved and the Wisconsin teaching appointment is postwar.
24|001dbe7d-1792-5551-a5c0-c5cca929cf61|Anthony Gerlette|269|I|A cemetery listing and obituary offer a same-name Army lead. They do not link the particular index filing or establish a dated pre-OSS employer or unit.
25|214c1be2-65c4-55b3-a8b9-8e0b437fd845|Pearl B Gerlowski|269|I|The B initial and original surname spelling are retained. Later same-surname directory results did not identify the earlier employment of this individual.
26|d230c7ac-5665-54ad-a444-bb7500389949|Gaston Germa|269|I|The French defense archive inventory lists Gaston Pierre Albert Germa, GR 16 P 252643. That is a named resistance dossier lead, not proof of an earlier unit or attribution to the French adjudant index row.
27|19e36101-b34e-5056-96ff-c6b3c2f3f7b7|Thomas German|269|I|The uninitialed name is not sufficient to identify any Thomas German in other military or civilian sources. No employer namesake is attributed.
28|b61fdb8d-eec4-5638-9971-89ab82989b37|Wilburt B German|269|I|The index prints Wilburt and the private Army field points to Wilbert B. German. The difference is plausible but no independent cross-reference justifies assigning the cook category.
29|ab4b58d8-650f-5edc-a246-9b499c2ae376|Stanley Gerr|269|I|Gerr and Gehr variants were treated as separate search leads. No prewar directory or official dated item confirms the indexed person's background.
30|1a401968-009a-55a9-a2e5-b910d2b6f44e|Gustave Gersbeck Jr.|269|I|The private Army match uses Gustav without a suffix; the PDF shows Gustave, Junior and Sgt. Burial leads do not resolve the suffix and original qualification. The Army code is indeterminate regardless.
32|b5ce26e8-6bd6-582e-8c98-636c2cf9bf76|Leo Gershoy|269|D|Academic sources support a qualified Sarah Lawrence faculty link for the distinctive-name historian. 1944 conference proceedings list the Office of War Information, but do not prove an OWI-to-OSS transfer or establish when OSS began.
33|17c9153f-9b8b-5b49-be01-262e2f43ad6b|Harry Gerson|269|O|The nonshared Army field agrees with the indexed name and dates a general managers or officials category. Other public Harry Gerson careers remain unlinked.
34|3d7cfe60-d5c2-552f-ae0a-d7dc3a7928b6|Kurt J Gerson|269|I|The J initial distinguishes this row. Wartime name results did not supply a second identifier or earlier workplace; nearby Gerson profiles are not evidence of a relationship.
35|79f7e214-3e67-5828-977a-20015e4a772f|Noel B Gerson|269|I|Trade press names a Noel B. Gerson with WGN's talent division and secondary biographies give wartime Army intelligence. No independent wartime item links the radio worker to this OSS folder, so the WGN lead is not published as employment.
36|40e3bcd7-fe8f-58e2-928c-1b9eb2bb45c2|Virginia B Gerson|269|I|The B initial was used to separate incomplete and later same-name results. No wartime item links a specific earlier job to this filing; other Gerson entries give no basis for attribution.
37|e446bdbe-725a-5f9f-b2b5-b37a29725694|Herbet H Gersten|269|I|The original Herbet and Army Herbert differ by one letter. Preserve both for review, do not silently repair the index or assign a job before confirming the crosswalk.
38|384b0140-1216-596f-bea8-7eda2054093d|Beeler A Gerstenkorn|269|O|The matched Army code records an unspecified type of foreman. A later planning appendix reproduces New York Telephone directory entries, which do not establish the same employer before OSS.
39|bc94f17d-c98a-5fe0-bf01-afc8722c5140|Maynard Gertler|269|O|Queen's confirms a 1939 degree, not employment. The matched Army line records a broad professional category. Wartime economic work and campus book reviews do not name a dated pre-OSS employer; the publishing house was formed later.
40|8c6940b9-dac4-5090-b073-a825e5146941|Abel Gervais|269|I|French-language resistance and unit results under the reversed name do not link a prior role or specific dossier to this entry.
41|48a49004-aaab-56f5-97b8-ac3e5af9538f|William L Geschwind|269|I|The L initial has no independent wartime linkage to the retrieved same-surname results. No earlier job was attributed.
42|ba72367a-ef17-54d1-9bec-c309019276ce|Charles H Gesner|269|I|Military burial and 22nd Infantry material supplies a possible name lead. Without a corroborated identifier or dated orders, it does not establish a pre-OSS 22nd Infantry posting.
43|f176b1b0-ba4e-584f-bc96-ec57221334c4|Orlando V Gesualdi|269|I|Exact and initial-variant searches did not corroborate an individual unit, school, or earlier workplace for this indexed name.
44|9fd53393-9d88-51fd-ad64-11067631d5c7|Samuel Getman|269|O|The protected Army match and the occupation code support a category for sales workers selling other than directly to consumers; the employer and product are not recorded.
45|8624e622-46b1-55e4-b5a4-51497bbc6473|John G Getz Jr.|269|I|The G initial and Junior suffix are preserved. Other John Getz listings do not make a unique identification or establish a wartime unit or a prior workplace."""
ROWS = {int(n): (pid, name, int(box), status, note) for n, pid, name, box, status, note in
        (row.split("|", 5) for row in DATA.splitlines())}
ARMY = {
    1: ("1942-07-10", "097", "manager or official, not elsewhere classified", 171),
    18: ("1942-08-25", "992", "student", 304),
    33: ("1941-10-10", "097", "manager or official, not elsewhere classified", 171),
    38: ("1942-08-22", "599", "foreman, not elsewhere classified", 175),
    39: ("1943-12-14", "039", "professional occupation, not elsewhere classified", 171),
    44: ("1943-07-16", "186", "salesperson or sales agent, except sales to consumers", 172),
}
DECISION_ROWS = (
    (1, "d7ea5bf4-afbe-52e9-9c5a-2e5ac12c1018", "accepted"),
    (3, "44766e0d-3543-514f-8b89-057acadce22c", "plausible"),
    (4, "ed20cfa1-6ac4-5afd-a191-d222c0b42f43", "conflicting"),
    (7, "2c432d4b-361b-5ba3-b829-2b873e679405", "plausible"),
    (17, "6f01060b-a4f9-5587-adb2-e0f142cd9129", "conflicting"),
    (18, "d42e606a-47ca-5eb9-bf94-fc09f1c28465", "accepted"),
    (28, "19242a6d-e800-5418-8a53-ecf9cee6385f", "plausible"),
    (30, "a4ccab80-d555-5bf8-a6b7-823c84d4e823", "plausible"),
    (33, "5cfc2498-ce4f-595f-846c-2e8cbc7adebe", "accepted"),
    (37, "9cab4ea8-327f-50e6-a1ed-7a36af32ae7c", "plausible"),
    (38, "75f1fd08-50a8-53b4-845c-4337720410f9", "accepted"),
    (39, "7b33de3a-c426-52d0-a694-1db9bc126ed0", "accepted"),
    (44, "67681045-b3d7-5779-83ef-5edee48b0ef1", "accepted"),
)
STATUS = {"O": "occupation_only_found", "I": "needs_identity_review", "C": "conflicting_sources",
          "A": "requires_archival_review", "D": "documented_prewar_employer_found"}
VARIANTS = {1: "Alex M. Georgiades", 2: "Alexander M. Georgiades", 3: "Demosthenis Georgiades", 4: "Isidoros Georgitsis; Ray Georgitsis",
            6: "Dominic Gerard", 7: "George Gergel", 8: "Henri Gerber sous-lieutenant", 11: "Pieter Roelof Gerbrands", 12: "Anthony Stanley Gerchman",
            13: "Fred Gerke", 16: "James P. Geraghty", 20: "Irving F. Gerk", 21: "Fred Gercke", 22: "William E. Gerke, Jr.",
            26: "Gaston Pierre Albert Germa", 28: "Wilbert B. German", 29: "Stanley Gehr", 30: "Gustav Gersbeck",
            32: "Léo Gershoy", 35: "Noel Bertram Gerson", 37: "Herbert H. Gersten", 39: "Emmanuel Maynard Gertler", 45: "John G. Getz, Jr."}


def ref(slug, locator=None, context=False):
    return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")


def index(row):
    locator = f"PDF p. 166 row {row}, Box {ROWS[row][2]}; protected fields withheld"
    if row == 4:
        locator += "; see also page 165 row 43"
    return ref("index", locator, True)


def sources():
    out = [dict(item, key=P + slug, access_date=DATE, locator=locator)
           for item, slug, locator in zip(official_sources(), ("index", "army", "tech", "codes"), (
               "PDF p. 166, rows 1–46; original names, initials, ranks and suffixes inspected",
               "ASNEF.FIN.DAT; bounded protected field comparisons for Boxes 268–269",
               "PDF physical pp. 44–46; date, name and civilian occupation fields",
               "Code No. 30, physical pp. 171, 172, 175 and 304; selected civilian categories",
           ), strict=True)]
    out[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 268–269",
                  rights_notes="Original names preserved. Protected identifiers withheld.")
    return out + [dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("greek-roster", "https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf", "SI Personnel in Greece as of 1 January 1945", "Office of Strategic Services", "Hellenic Literary and Historical Archive (ELIA–MIET)", "1945-01-01", "Wartime Greece personnel table, Alexander M. Georgiades, 1st Lt.", A),
        ("georgiades-report", "https://www.elia.org.gr/userfiles/pdf_archieve/1945%2011-2945%20Evros%2C%20Demertzis%2C%20Odysseus%2C%20Stathatos%2C%20Athinodoros%2C%20Tsaous%2C%20Miller%2C%20EAM-ELAS%2C%20Orestes%2C%20%5B25%20pgs%5D%20226-211-WN13414%20%28Admin%29.pdf", "Report on Field Conditions: Greece", "Alexander M. Georgiades, U.S. Army; Office of Strategic Services", "Hellenic Literary and Historical Archive (ELIA–MIET)", "1945-10-13", "Report title and heading following the forwarding letters; ELIA archive bundle RG 226, entry 211", A),
        ("gerbrands", "https://www.stichtingargus.nl/bvd/publicaties/engelen-geschiedenis.pdf", "Geschiedenis van de Binnenlandse Veiligheidsdienst", "Dick Engelen", "SDU Uitgevers; Stichting Argus scan", "1995", "Section on Kabinets-afdeling KB, Pieter Roelof Gerbrands biographical paragraph and note 4", C),
        ("gerlach-memorial", "https://seer.ufu.br/index.php/revistabrasileiracartografia/issue/download/2532/495", "Dr. Arch C. Gerlach", None, "Revista Brasileira de Cartografia; notice from the Pan American Institute of Geography and History", "1972", "Printed p. 41, paragraph on geography degrees in 1933, 1935 and 1943 and following paragraph on wartime and postwar work", B),
        ("gerlach-aag", "https://www.geomentors.net/presidents-of-the-aag.html", "Presidents of the AAG", "American Association of Geographers", "GeoMentors", None, "Arch Gerlach entry; wartime OSS map work", B),
        ("sdsu-name", "https://ens.sdsu.edu/history/1921-1935", "1921–1935", "San Diego State University", "San Diego State University", None, "Institutional timeline; period name State Teachers College of San Diego", B),
        ("gershoy-faculty", "https://www.sarahlawrence.edu/archives/exhibits/making-faces/", "Making Faces: 1940s Caricatures of the Sarah Lawrence Community", "Sarah Lawrence College Archives", "Sarah Lawrence College", None, "April 1943 Faculty Show and caricature list", B),
        ("gershoy-aha", "https://www.historians.org/wp-content/uploads/2024/08/1941-Annual-Report.pdf", "Annual Report of the American Historical Association for 1941", "American Historical Association", "American Historical Association", "1941", "Annual meeting proceedings and program; Leo Gershoy's Sarah Lawrence affiliation", A),
        ("gershoy-owi", "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0CC43B390A98CA76B3BB46F2D9CD0178/S0003055400048243a.pdf/fortieth_annual_meeting_of_the_american_political_science_association.pdf", "Fortieth Annual Meeting of the American Political Science Association", "American Political Science Association", "American Political Science Review", "1945", "1944 annual meeting, session on French reconstruction; Leo Gershoy listed with OWI", C),
        ("gertler-queens", "https://www.queensu.ca/alumni/community/awards-and-fellowships/distinguished-alumni-achievement-award/past-recipients", "Distinguished Alumni Achievement Award Past Recipients", "Queen's University", "Queen's University Alumni", None, "2002, Maynard Gertler, BA ’39", B),
        ("gertler-profile", "https://www.themetropolitain.ca/eng/articles/view/980", "Maynard Gertler: Editor, publisher, pacifist, farmer and activist (1916–2011)", "Alan Hustak", "The Métropolitain", "2011", "Early biography, studies, Army and wartime chronology", C),
        ("gertler-obit", "https://www.legacy.com/us/obituaries/nytimes/name/maynard-gertler-obituary?id=26642935", "Maynard Gertler obituary", None, "The New York Times; Legacy.com archive", "2011", "Career paragraphs; U.S. Army and wartime agency work, Queen's alumni award", C),
    )]


def claim(row, slug, kind, text, paraphrase, match, timing, quality, confidence, refs, affiliation=None):
    return dict(key=P + slug, person_id=ROWS[row][0], affiliation_key=affiliation, claim_type=kind, claim_text=text,
                evidence_paraphrase=paraphrase, identity_match_assessment=match, match_notes=match,
                temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                publication_status={"high": "published", "medium": "publish_qualified", "conflicting": "conflicting"}[confidence],
                sources=[index(row), *refs])


def army_match(row):
    extra = " The Army gives an M initial not printed on this row; the lieutenant row has a different field." if row == 1 else ""
    return "The Army name and a nonshared protected field agree with the index row." + extra


def build_bundle():
    affiliations, claims = [], []
    organizations = [
        dict(key="san-diego-teachers", canonical_name="State Teachers College of San Diego", historical_name="State Teachers College of San Diego",
             aliases=["San Diego State Teachers College"], organization_type="college", sector="academia_and_research",
             country="United States", state_or_region="California", city="San Diego",
             normalization_notes="The institutional timeline documents this name for 1933. The modern successor, San Diego State University, is not used as the historical name."),
        dict(key="sarah-lawrence", canonical_name="Sarah Lawrence College", historical_name="Sarah Lawrence College",
             organization_type="college", sector="academia_and_research", country="United States", state_or_region="New York", city="Bronxville"),
        dict(key="queens", canonical_name="Queen's University", historical_name="Queen's University", organization_type="university",
             sector="academia_and_research", country="Canada", state_or_region="Ontario", city="Kingston"),
    ]
    for row, (date, code, occupation, page) in ARMY.items():
        slug = f"{row}-army"
        timing = "An Army-entry occupational observation only. The code does not name a school or employer or establish the person's entry into OSS."
        affiliations.append(dict(key=P + slug, person_id=ROWS[row][0], role_title=occupation, occupation=occupation,
                                 relationship_type="student" if code == "992" else "unknown", start_date=date, end_date=date,
                                 date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                 identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
                                 publication_status="publish_qualified", research_notes=timing))
        claims.append(claim(row, slug, "occupation", f"The {date} Army entry records the civilian category {occupation}.",
                            f"The historical code {code} supports the broad category, not a named employer, school or exact duty.", army_match(row),
                            timing, A, "medium", [ref("army", f"Army entry dated {date}; protected field withheld"), ref("tech", context=True),
                                                  ref("codes", f"Code No. 30, physical PDF p. {page}, category {code}")], P + slug))

    matches = {
        2: "The wartime OSS roster gives Alexander M. Georgiades and his first-lieutenant rank. The later wartime service report supplies the same given name, initial and surname. Neither document cross-references the separate Alex entry.",
        11: "The distinctive surname and Pieter R. agree with Pieter Roelof Gerbrands in the Dutch history. That account does not cross-reference an OSS folder or the indexed first-lieutenant grade.",
        23: "The institute notice gives the exact distinctive name Arch C. Gerlach and describes wartime strategic-services cartography. The American Association of Geographers independently identifies his OSS map work.",
        32: "The distinctive full name matches the academic and 1944 government records. The sparse OSS index row lacks independent corroborators such as an assignment or folder-linked biographical record, so the attribution remains qualified.",
        39: "The exact indexed name and a nonshared Army field match the wartime record. The obituary corroborates wartime U.S. Army and federal agency work and the Queen's connection; Queen's confirms the degree under the same distinctive name.",
    }
    def affiliation(row, slug, organization, wording, role, kind, year, text, para, timing, refs, confidence="high"):
        affiliations.append(dict(key=P + slug, person_id=ROWS[row][0], organization_key=organization, organization_name_as_found=wording,
                                 relationship_type=kind, role_title=role, start_date=year if kind == "employment" else None,
                                 end_date=year, date_precision=timing, pre_oss_temporal_basis="documented_prewar",
                                 employer_name_status="named" if kind == "employment" else None,
                                 identity_confidence="high_confidence" if confidence == "high" else "probable",
                                 claim_confidence=confidence, source_quality=B,
                                 publication_status="published" if confidence == "high" else "publish_qualified", research_notes=timing))
        claims.append(claim(row, slug, "other_pre_oss_affiliation", text, para, matches[row], timing, B, confidence, refs, P + slug))

    affiliation(23, "gerlach-sandiego", "san-diego-teachers", "Universidade Estadual em San Diego", "geography student", "student", "1933",
                "Arch C. Gerlach earned a geography bachelor's degree in San Diego in 1933.",
                "The institute notice names the state college in San Diego. The university's institutional timeline establishes the teachers college name then in use.",
                "The 1933 degree predates OSS; enrollment dates are not stated.", [ref("gerlach-memorial"), ref("sdsu-name"), ref("gerlach-aag", context=True)])
    affiliation(23, "gerlach-uc", None, "Universidade da Califórnia (campus not specified)", "graduate geography student", "student", "1935",
                "Arch C. Gerlach earned a geography master's degree at the University of California in 1935; the campus is unspecified.",
                "The institute notice gives the institution and degree, but not the campus. No campus identity or campus-level employer is inferred.",
                "The degree dates to 1935. The 1943 Washington doctorate is not assigned as pre-OSS because its relation to OSS intake is uncertain.",
                [ref("gerlach-memorial"), ref("gerlach-aag", context=True)])
    affiliation(32, "gershoy-sarah-lawrence", "sarah-lawrence", "Sarah Lawrence College", "history faculty", "employment", "1941",
                "The evidence points to the Sarah Lawrence College historian Leo Gershoy as this index entry; he was affiliated with the college in 1941.",
                "The contemporary historical association program identifies Gershoy with Sarah Lawrence and the college archive identifies him with its faculty. A 1944 meeting identifies him with the Office of War Information, not a transfer to OSS.",
                "The 1941 faculty affiliation predates OSS. Later appointment dates and the last civilian role are not established.",
                [ref("gershoy-aha"), ref("gershoy-faculty"), ref("gershoy-owi", context=True)], "medium")
    affiliation(39, "gertler-queens", "queens", "Queen's University", "student of mental and moral philosophy", "student", "1939",
                "The Queen's University alumni register records Maynard Gertler's 1939 bachelor's degree.",
                "The institutional register records the degree; a contemporary retrospective reports his philosophy studies. Neither establishes employment by the university or by the paper that ran his reviews.",
                "Degree awarded in 1939. Enrollment start and a last civilian employer are not established.",
                [ref("gertler-queens"), ref("gertler-profile"), ref("gertler-obit", context=True), ref("army", context=True)])

    claims.extend([
        claim(2, "georgiades-roster", "identity", "An OSS roster lists Alexander M. Georgiades as a first lieutenant.",
              "The January 1945 roster gives name and grade; the archival field report gives the same full name.", matches[2],
              "Both items document OSS-era work, not an earlier employer or an Army volunteer role in Greece.", A, "high",
              [ref("greek-roster"), ref("georgiades-report")]),
        claim(4, "shared-georgitsis-georges", "identity", "Isisdoros Georgitsis and Ray Georges are distinct index entries that share a protected field.",
              "The Army record uses Isidoros Georgitsis. The original index retains Isisdoros. The unverified alias lead does not determine whether the two files describe one person.",
              ROWS[4][4], "No prior employment or wartime assignment is transferred through the disputed connection.", A, "conflicting", [ref("army")]),
        claim(11, "gerbrands-lead", "identity", "Pieter Roelof Gerbrands is a plausible match; his relationship to this OSS filing is not confirmed.",
              "Dutch institutional history documents this man's Bureau Inlichtingen work by March 1943. The source does not identify the matching OSS file or grade.", matches[11],
              "No chronology between the Dutch service and any OSS assignment is established.", C, "medium", [ref("gerbrands")]),
        claim(17, "gerginske-conflict", "identity", "The protected field in the Thomas O. Gerginske row matches a different name in the Army database.",
              "The two recorded names differ independently in given name and surname; no alias evidence was found.", ROWS[17][4],
              "The conflicting entry provides no occupation or date attributable to Thomas O. Gerginske.", A, "conflicting", [ref("army")]),
    ])
    update_rows, attempts = [], []
    reviewed_sources = {2: 4, 4: 3, 7: 2, 8: 2, 11: 3, 12: 2, 17: 2, 23: 5, 24: 3, 26: 2, 30: 3, 32: 5, 35: 2, 38: 5, 39: 7, 42: 3}
    special = {
        2: "Check the Box 268 files, Pittsburgh directories, and the OSS administrative profile cited in Time on the Mountain (printed pp. 240–242). Do not transfer the adjacent Alex occupation without a cross-reference.",
        4: "Verify the original WWII draft-card name and alias line without collecting addresses, and compare Box 268 files for the two separately indexed names.",
        11: "Compare Box 268 against Dutch National Archives interrogation and Ministry of War London files (JUSLON 5266; MvO Londen 2775). Seek a rank or personnel cross-reference and date before attributing the assignment.",
        13: "Request both captain folders in Box 268 and compare signatures and dates; keep the two indexed spellings distinct.",
        21: "Request both captain folders in Box 268 and compare signatures and dates; keep the two indexed spellings distinct.",
        23: "Check the 1935 registrar record for the University of California campus and Box 269 for his immediate predecessor and any civilian work between study and OSS.",
        26: "Compare Box 269 with French Service historique de la Défense dossier GR 16 P 252643 and seek dated records of earlier service.",
        32: "Use Sarah Lawrence faculty appointment records and Box 269 to verify the academic identity, employment endpoints and any transfer from OWI.",
        35: "Compare the Box 269 record with Chicago WGN personnel records and Army intelligence orders; keep the radio employer as a lead until the wartime match is corroborated.",
        39: "Request Box 269 and check Queen's papers and dated 1939–43 sources for named civilian work and the ordering of government service.",
    }
    for row, (pid, name, box, status, note) in ROWS.items():
        conf = "high_confidence" if row in ARMY or row in {2, 23} else "probable" if row in {11, 32} else "conflicting" if status == "C" else "ambiguous"
        match = matches.get(row) or (army_match(row) if row in ARMY else note)
        action = special.get(row, f"Compare the Box {box} personnel file with a dated directory, military order or institutional record that identifies an earlier workplace or affiliation.")
        update_rows.append(dict(person_id=pid, identity_status=conf, identity_evidence=match, research_status=STATUS[status],
                                manual_review_required=conf != "high_confidence", archival_review_priority="critical" if status == "C" else "high",
                                next_action=action, name_variants=[VARIANTS[row]] if row in {1, 39} else None))
        query = (f'Original index p. 166/{row}: "{name}" with Office of Strategic Services, WWII, prewar occupation, employer and biography; '
                 f'official-domain discovery for NARA, CIA, GovInfo or Library of Congress. Targeted variant/secondary terms: {VARIANTS.get(row, name)}.')
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review", query_text=query,
                             query_variant_type="cohort_exact_archival_and_occupation_discovery", started_at=DATE + "T03:01:00-05:00",
                             completed_at=DATE + "T03:06:35-05:00", outcome="source_reviewed", sources_reviewed=reviewed_sources.get(row, 4 if row in ARMY else 1),
                             candidate_sources_rejected=int(row in {2, 3, 4, 7, 8, 12, 17, 23, 24, 26, 28, 30, 35, 37, 38, 42}),
                             rejection_reasons=note if row in {2, 3, 4, 7, 8, 12, 17, 23, 24, 26, 28, 30, 35, 37, 38, 42} else None,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1076-p166-v1"))
    return dict(bundle_version="batch-1076-p166-v1", reviewer="Before OSS page 166 evidence review",
                sources=sources(), organizations=organizations, affiliations=affiliations, claims=claims,
                research_attempts=attempts, person_updates=update_rows)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, cid, decision in DECISION_ROWS:
            writer.writerow(("candidate_match", cid, decision, ROWS[row][4], "Before OSS page 166 reviewer", "army-page166-v1"))
