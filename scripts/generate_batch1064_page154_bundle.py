"""Source-reviewed page 154 dispositions, disjoint from the Isaiah Frank checkpoint."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1064_opening_bundle import ROOT, source

OUTPUT = ROOT / "research/evidence-page154-francis-frasca-review_batch-1064_2026-11-28.json"
VERSION = "before-oss-b1064-page154-v1"
A = "A_direct_official"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"

COHORT = """1|ee978171-fe71-5483-bad5-4d70717c0459|Robert L Francis
2|0f4f18b1-a805-5630-bb64-1ccf7dd8c1e1|Robert D Francis
3|c81d334c-e565-5317-a285-3643bd4b8c76|Robert J Francis
4|1abd94fb-6156-53f6-8598-adb93a848487|Ray J Francisco
5|a017bc1f-8d9b-5a79-b54d-45d3ac44c1d6|Franck
6|1579aedc-bb45-56ca-ad99-664f5ad0ea93|Rachel L Franck
7|ff0307f3-640b-5cc6-a666-73aa7a0e1f15|Joseph M Franckenstein
8|ac6694bd-46c8-50d7-8039-08d8d66342ea|Leonard Franczyk
9|d7bd4c1f-652f-55f6-a9ae-c3ba42eabfeb|Demetrios Frangas
10|0f5d02e9-e054-5242-90d9-d2af6d422cb6|Paul Frangis
11|afdcb0c6-f4e6-515c-85a9-21c2c608ebf4|Paul N Frangis
12|7a911556-fca1-5b2c-85d8-e4285a529e11|Charles A Frank
13|96f19edf-ae8a-5e23-bd54-5ca8221af91b|Charles P Frank
14|c836e27c-f33c-5b2f-82d0-1ea95cb665ec|Don Frank
15|5712c7d3-f2b8-5c9b-be95-7bed5bc00a71|Harry H Frank
17|c60ee135-f3e5-5a9c-8706-5cfd9dad1cbe|Joseph G Frank
18|1f0132fd-1b55-5d03-92e4-b86c69efe045|Thomas Frank
19|c06ec715-8b9d-5fd0-b578-69e4f67e2881|Calvin P Franke
20|c9f4934f-6bae-5c05-b29e-f73f8faa3d0f|Hans H Frankel
21|490dcd54-5442-58ec-9e1c-28069fb43c6e|Herman Frankel
22|95aa5c3f-4bb9-5269-88f7-5ed9221e46eb|Joyce D Frankel
23|c9042d3a-5b16-5678-b35e-7c9e4807e350|Joseph Frankenstein
24|124667a7-8910-5f0a-8b40-6e8a127bbd7c|Estelle S Frankfurter
25|fb76c5e1-5dca-56af-a4ec-4066766db988|Harold S Frankland
26|4dcb9a1f-44ea-55ae-af1a-5ff65a2cd867|Daniel B Franklin
27|577a507d-89d5-5653-921a-ccd20efe9138|Elizabeth A Franklin
28|b38aa092-78ee-53d6-976c-18d277307ab2|Florence R Franklin
29|a03a6810-8581-5d69-bd22-9c35c260b399|Guy E Franklin
30|fe467d5a-20fb-5291-bdec-20a3c8088823|Harry J Franklin
31|6f270daa-e7c8-5ea1-8444-ab7efa6d147c|James R Franklin
32|903b1f84-6657-53de-8b87-3f2ccc2c4462|Mayer J Franklin
33|f23e2141-eb25-51fa-8154-3694dca95b34|Norman R Franklin
34|b0772f5a-1055-5035-8a90-def751d2f556|Reginald M Franklin
35|d4cfe75f-ae5a-58be-af1e-9d4a10ae56c7|Robert B Franklin
36|9655f91c-0a41-5ad5-bd4b-794b921df29a|Sidney A Franklin
37|53fd7733-cfcc-5301-a335-29ae10fa375d|S T Franks
38|d5bf32df-100f-5780-b5ea-3fa60e432b10|Anthony P Frano
39|3fd98d44-6cf7-55ec-b6f1-8a68e3a5bbca|Jack D Frantz
40|eb8033c7-3161-5b98-bf1a-5d836b347867|M A Frantz
41|69a3023c-c2b0-5e97-b94f-bc64edadcd95|Merl W Frantz
42|99788a27-9fd9-5ee9-a425-1173c5388afe|William R Franz
43|ee11e69c-28a7-52fe-bd6e-578580094efc|Raymond Franzen
44|e5187001-933a-5305-b2fc-7b1d6b1a28c5|Carl A Franzmann
45|944b851c-8431-5b1d-afef-47272c1ff967|John T Franzoso
46|61a0d9c1-9567-59a9-8f03-ee19b8a14f97|Joseph D Frasca"""
ROWS = {int(row): (person, name) for row, person, name in (line.split("|") for line in COHORT.splitlines())}

ARMY = {
    1: ("1942-02-02", "444", "compositor or typesetter", 173),
    2: ("1943-06-14", "048", "draftsperson", 171),
    7: ("1942-08-15", "024", "musician or music teacher", 171),
    9: ("1943-04-17", "770", "fireman other than a process fireman", 174),
    10: ("1943-07-08", "992", "student", 304),
    25: ("1942-01-13", "806", "unskilled dairy-products processing occupation", 173),
    26: ("1944-02-01", "105", "general office clerk", 171),
    33: ("1942-10-13", "992", "student", 304),
    34: ("1942-08-19", "117", "file clerk", 171),
    36: ("1942-12-15", "992", "student", 304),
    38: ("1942-04-18", "736", "chauffeur or bus, taxi, truck, or tractor driver", 174),
}
ARMY_ABSENT = {8, 41, 45}
IDENTITY_REVIEW = {5, 11, 13, 23, 37, 39, 40, 43, 44}
DUPLICATE_GROUP = "p154-paul-frangis-variants-b608"
OFFICIAL_SCOPE = "NARA, CIA Reading Room and Library of Congress site search (not an API request)"

SPECIFIC = {
    1: "The nearby Robert D and Robert J rows have different middle initials. A published 351st Bomb Group lead lacks a separate connection to this index row.",
    3: "Keep separate from the Robert D and Robert L records; neither provides a link to the J-initial entry.",
    5: "The given-name cell prints an asterisk, the grade cell Col, and the note is clipped. Do not supply a given name or assign a nationality from a namesake.",
    7: "Among the three similar entries only this row has a demonstrated match to the 1942 Army record, whose year of birth and Austrian nativity agree with the historical study. The other rows are not merged.",
    8: "The Polish historical article identifies a wartime OSS role, not an earlier job. The frozen Army bulk file contains no entry for the indexed identifier.",
    9: "The raw Army matcher flags the difference between Demetrios and Demetrius. Reviewed same surname and nonshared identifier plus a wartime-service roster and Greek service memorial corroborate the variant. Both printed forms are retained.",
    10: "The Army record tied to this row gives student status and no school. The neighboring middle-initial row may be related, but does not share an independently verified identifier and receives no copied affiliation.",
    11: "A Greek OSS roster and memorial name Paul N. Frangis. The row has no identifier to compare with the adjacent Paul Frangis; the Army student result is not copied here.",
    12: "Use the printed lieutenant grade to distinguish the row from Charles P Frank and similarly named civil records.",
    13: "The note reads French. U.S. and French records did not establish which possible military or civilian subject matches Box 248. The note does not establish an employer or branch.",
    20: "The published sinology career could not be linked independently to the Box 248 entry; do not inherit university appointments or training.",
    23: "Box 248 has no middle initial or identifier and the note is clipped. The separate exact-spelling Box 247 row has a match to the documented veteran; this row does not inherit it.",
    24: "The note is clipped in the index. Contemporary records and an official history distinguish prewar NLRB staff work from COI's Foreign Information Service; the FIS transition to OWI means no direct OSS transfer should be inferred.",
    33: "This record dates student status at entry; the printed first-sergeant grade is not an enlistment date or school identity.",
    37: "The index gives only initials; no documented full name was corroborated.",
    39: "The eligible Army identifier returns a different surname and given name. No occupation code or biography from that row is assigned to Jack D Frantz.",
    40: "The initial-only record cannot be expanded safely or combined with Jack D or Merl W Frantz.",
    41: "The eligible Army identifier returned no record in this file. Keep Merl W Frantz apart from both neighboring Frantz entries.",
    42: "The nonshared Army match gives civilian code 958. In the reviewed list on physical page 174, the meatcutter category is printed with prefixes 5 and 7 only; no matching full code or publication-ready occupation is inferred.",
    45: "The eligible Army identifier returned no record. A later same-name record does not establish employment before OSS.",
}


def ref(key, locator=None, context=False):
    return dict(source_key="b1064p154-" + key, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    refs = [dict(old, key="b1064p154-" + key, locator=loc)
            for old, key, loc in zip(prior_official_sources(), ("index", "army", "tech", "codes"), (
                "PDF p. 154, rows 1–46, visually checked",
                "ASNEF.FIN.DAT; exact private identifier crosswalks and reviewed name variants on PDF p. 154",
                "Physical pp. 44–46, name, entry date, nativity and occupational layout",
                "Physical pp. 157, 171, 173, 174 and 304; Code No. 70 and Code No. 30",
            ), strict=True)]
    refs[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 247–249", rights_notes="Full protected identifiers withheld.")
    metadata = [
        ("fran-roster", "https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf", "Members of the 10th Mountain Division", None,
         "Denver Public Library", None, "Roster entry for Joseph M C Franckenstein, 87th Inf", B),
        ("fran-born", "https://mountaintroops.lbg.ac.at/database/?lang=en", "Mountain Troops: database", None,
         "Ludwig Boltzmann Institute for Research on Consequences of War", None, "Alphabetical entry for Joseph Franckenstein, birth year and location", B),
        ("fran-kiska", "https://mountaintroops.lbg.ac.at/essay/shots-in-the-mist-the-battle-for-kiska/?lang=en", "Shots in the Mist: The Battle for Kiska", None,
         "Ludwig Boltzmann Institute for Research on Consequences of War", None, "Wartime assignment in the 87th Infantry and discussion of returning personnel", B),
        ("fran-neh", "https://www.neh.gov/humanities/2018/spring/feature/kay-boyle-knew-everyone-and-saw-it-all", "Kay Boyle Knew Everyone and Saw It All", "Sandra Spanier",
         "National Endowment for the Humanities", "2018", "Wartime chronology of Joseph Franckenstein; Mountain Infantry before OSS", B),
        ("fran-ap", "https://dailyiowan.lib.uiowa.edu/DI/1953/di1953-04-11.pdf", "U.S. Official Refuses To Accept Firing", "Associated Press",
         "The Daily Iowan; University of Iowa", "1953-04-11", "Printed p. 6, opening paragraphs; Joseph M. Franckenstein and OSS service", C),
        ("frang-rost", "https://ossog.info/personnel.html", "Office of Strategic Services Operational Groups: Personnel", None,
         "OSS Operational Groups history project", None, "Greek Groups I and II, named wartime roster entries", C),
        ("frang-mem", "https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=2",
         "Greek/U.S. Operational Group monument roster", None, "American War Memorials Overseas", None,
         "Inscription transcription; entries for Demetrius Frangas and Paul N. Frangis", B),
        ("nlrb", "https://www.govinfo.gov/content/pkg/SERIALSET-10446_00_00-003-3109-0001/pdf/SERIALSET-10446_00_00-003-3109-0001.pdf",
         "National Labor Relations Act: Report of the Special Committee to Investigate the National Labor Relations Board",
         "U.S. House of Representatives, Special Committee", "Government Printing Office", "1940-12-30 (ordered printed); 1941 (publication)",
         "H. Rept. 3109, part 1, printed p. 121; Secretary’s Office staff roster", A),
        ("gross", "https://rmc.library.cornell.edu/EAD/htmldocs/KCL04057.html", "Guide to the James Gross NLRB Files, 1933–1977", None,
         "Cornell University, Kheel Center", None, "KCL04057; box 1 folder 28 and box 2 folder 7", B),
        ("fis", "https://text-message.blogs.archives.gov/2018/08/07/the-importance-of-australia-1941/", "Estelle Frankfurter to Nelson Poynter: Memorandum on Australia", "Estelle Frankfurter",
         "National Archives, The Text Message", "1941-12-01", "Original memorandum; RG 208, Entry NC-148-353A, file Arabia, Australia & Australian Conference, NAID 1013120", A),
        ("jan42", "https://text-message.blogs.archives.gov/2018/07/12/british-opinion-about-the-united-states-after-pearl-harbor/",
         "Estelle Frankfurter to Robert Sherwood and others: British opinion report", "Estelle Frankfurter (cover memorandum)", "National Archives, The Text Message",
         "1942-01-28", "Report attachment, file England; RG 208, Entry NC-148-353A, NAID 1013120", A),
        ("troy", "https://www.cia.gov/readingroom/docs/CIA-RDP90-00708R000600120001-0.pdf", "Donovan and the CIA: A History of the Establishment of the Central Intelligence Agency",
         "Thomas F. Troy", "Central Intelligence Agency, History Staff; FOIA Reading Room", None, "Ch. V, ‘The First Six Months,’ physical text following printed p. 79; CIA-RDP90-00708R000600120001-0", A),
        ("owi", "https://www.lexisnexis.com/documents/academic/upa_cis/2640_womenlabor1.pdf", "Women and Labor: microfilm guide", None,
         "University Publications of America", None, "Mary Anderson speech entry, September 1942; attribution of request to the Office of War Information", B),
        ("franczyk", "https://archiwum.ipn.gov.pl/download/1/18434/1-34074.pdf", "Agenci SOE i OSS w Jugosławii", "Waldemar Grabowski",
         "Institute of National Remembrance (Poland)", "2011", "Named roster of OSS personnel in Yugoslavia, Leonard Franczyk", C),
        ("franzmann", "https://storage.googleapis.com/mnhs-org-support/mn_history_articles/22/v22i04p404-448.pdf", "Review of The Early History and Background of the School of Agriculture at University Farm, St. Paul",
         None, "Minnesota History, Minnesota Historical Society", "1941-12", "Printed p. 412, book notice credits Carl A. Franzmann as an assistant", C),
        ("franzmann-meeting", "https://storage.googleapis.com/mnhs-org-support/mn_history_articles/20/v20i02p176-219.pdf", "Minnesota History, reviews and news, June 1939", None,
         "Minnesota Historical Society", "1939-06", "Society notices naming Carl A. Franzmann of St. Paul", C),
        ("franzen", "https://web.mit.edu/morrishalle/pubworks/papers/1979_Halle_Biographical_Supplement_Roman_Jakobson_International_Encyclopedia_of_the_Social_Sciences.pdf",
         "International Encyclopedia of the Social Sciences, Biographical Supplement", None, "Macmillan; copy at MIT", "1979",
         "Elmo Roper entry, personnel discussion; names Raymond Franzen without establishing employment dates or OSS identity", C),
    ]
    return refs + [source("b1064p154-" + key, *args) for key, *args in metadata]


def organizations():
    return [
        dict(key="87th-infantry", organization_id="80ccc3f5-a082-5855-8bb5-17622bfd5fcd",
             canonical_name="87th Mountain Infantry Regiment", historical_name="87th Infantry Regiment",
             aliases=["87th Inf", "87th Mountain Infantry"], organization_type="Army infantry regiment", sector="military",
             country="United States", normalization_notes="The Denver Public Library roster abbreviates the regiment as 87th Inf. Battalion headquarters is not a separate employer."),
        dict(key="nlrb", organization_id="ff44a1b8-3794-5839-bf93-0471ce4d5578",
             canonical_name="National Labor Relations Board", historical_name="National Labor Relations Board",
             aliases=["NLRB"], organization_type="federal agency", sector="federal_government",
             country="United States", normalization_notes="Reuses the reviewed canonical federal organization."),
        dict(key="fis", organization_id="80673d7f-1048-5e23-b526-3377e0cb13f2",
             canonical_name="Foreign Information Service", historical_name="Foreign Information Service", aliases=["FIS"],
             organization_type="U.S. foreign information service", sector="federal_government", city="Washington",
             state_or_region="District of Columbia", country="United States", active_dates="1941-1942",
             normalization_notes="Modeled separately from its successor Office of War Information; the source's earlier date language is preserved in notes rather than silently corrected."),
    ]


WITHHELD = {
    11: ("The roster and memorial document a Paul N. Frangis in the Greek OSS contingent; without a verified link between the two index entries they do not give Box 247's middle-initial row the Army or student evidence tied to the other row.", ("frang-rost", "frang-mem"), C),
    43: ("The biographical entry names a Raymond Franzen associated with Elmo Roper's work. It gives no independent Box 249 link and does not date this person's employment before OSS.", ("franzen",), C),
    44: ("A 1941 book notice credits a Carl A. Franzmann with historical research assistance in Minnesota, and a 1939 society notice supplies local context. Neither independently connects the researcher to the Box 249 OSS record or specifies the research project's payroll employer.", ("franzmann", "franzmann-meeting"), C),
}

FRAN_IDENTITY = ("This exact-spelling index entry and the Army record agree in name and nonshared private identifier. "
                 "The birth year and Austrian nativity agree with the Mountain Troops project, whose history and the Denver Public Library roster independently identify the 87th Infantry service. "
                 "The nearby Franchenstein and Frankenstein entries are not merged or assigned this evidence.")
ESTELLE_IDENTITY = ("The distinctive name links the indexed Estelle S Frankfurter to Estelle Frankfurter's NLRB staffing record and her signed, dated COI work. "
                    "The contemporary sources consistently identify a Washington federal staff member; they do not expand the S in the index. No family relationship is used as the identity bridge.")
FRANGAS_IDENTITY = ("Same unusual surname and nonshared private identifier. The Army and the wartime roster use Demetrius; the index prints Demetrios. "
                   "The wartime group roster and service memorial corroborate the alternate spelling. A human reviewer accepted the first-name variant; no source spelling changed.")


def add_army(affs, claims, row, index_ref, match):
    person, _ = ROWS[row]
    date, code, category, page = ARMY[row]
    student = code == "992"
    key = f"b1064p154-row{row}-army"
    relation = "student" if student else "unknown"
    fields = {} if student else {"occupation": category}
    label = "school or employer" if student else "employer"
    timing = ("The date is the Army-entry observation, not the beginning or end of the activity. "
              "It does not establish the sequence relative to OSS service.")
    affs.append(dict(key=key, person_id=person, role_title=category, **fields, relationship_type=relation,
                     start_date=date, end_date=date, date_precision="Army-entry observation only",
                     pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                     claim_confidence="medium", source_quality=A, publication_status="publish_qualified", research_notes=timing))
    references = [index_ref, ref("army", f"Army entry dated {date}; private identifier withheld"), ref("tech", context=True),
                  ref("codes", f"Code No. 30 {('1942 amendment, ' if student else '')}physical p. {page}; code {code}")]
    if row == 9:
        references += [ref("frang-rost", context=True), ref("frang-mem", context=True)]
    claims.append(dict(key=key, person_id=person, affiliation_key=key,
                       claim_type="other_pre_oss_affiliation" if student else "occupation",
                       claim_text=f"The Army entry record dated {date} gives the category {category}. It names no {label}.",
                       evidence_paraphrase=f"The Army record gives civilian code {code}; the visually checked code list defines it as {category}.",
                       identity_match_assessment=match, temporal_assessment=timing,
                       match_notes="Do not infer a named organization, civilian employer, or direct OSS assignment from the category.",
                       claim_confidence="medium", source_quality=A, publication_status="publish_qualified", sources=references))


def add_named(affs, claims, row, *, org, source_name, role, relation, start, end, precision,
              match, timing, statement, evidence, sources, quality):
    person, _ = ROWS[row]
    key = f"b1064p154-row{row}-{org}"
    affs.append(dict(key=key, person_id=person, organization_key=org, organization_name_as_found=source_name,
                     role_title=role, relationship_type=relation, start_date=start, end_date=end, date_precision=precision,
                     pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence", claim_confidence="high",
                     source_quality=quality, publication_status="published", research_notes=timing))
    claims.append(dict(key=key, person_id=person, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                       claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=match,
                       temporal_assessment=timing, match_notes=match, source_quality=quality,
                       claim_confidence="high", publication_status="published", sources=sources))


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (pid, name) in ROWS.items():
        box = 247 if row < 12 else (248 if row < 39 else 249)
        started = "2026-11-28T23:14:00-05:00"
        completed = "2026-11-28T23:21:00-05:00"
        index_ref = ref("index", f"PDF p. 154, row {row}; protected identifier withheld", True)
        status, priority, identity, match, aliases = "requires_archival_review", "high", None, None, None
        action = f"Review Box {box} for identifiers and dated evidence of the person's last pre-OSS work or assignment."
        notes = ["Reviewed the original index row and ran exact-name discovery, official-domain searches and dated occupation/directory discovery. Search listings alone are not treated as evidence."]
        count = 2 if row in ARMY_ABSENT | {39} else 1
        rejected, reasons = 0, None
        if row in IDENTITY_REVIEW:
            status, priority = "needs_identity_review", "critical"
        if row in {11, 23, 39}:
            identity = "ambiguous"
        if row == 11:
            match = SPECIFIC[row]
            action = "Compare both Box 247 Frangis entries in the original folder(s) for an independent identifier; do not copy student status or merge either entry from a shared surname."
        if row == 23:
            match = SPECIFIC[row]
            action = "Compare the Box 248 folder with both Box 247 Franchenstein/Franckenstein entries; retain printed spellings and withhold the infantry biography here."
        if row == 39:
            match = SPECIFIC[row]
            rejected, reasons = 1, match
            action = "Compare the Box 249 personnel file and the original enlistment card image; no occupation from the conflicting bulk hit."
        if row in ARMY:
            date, code, category, _ = ARMY[row]
            identity = "high_confidence"
            match = "Reviewed agreement of the exact or compatible indexed name and a nonshared private identifier in the official Army record."
            if row == 7:
                match = FRAN_IDENTITY
            if row == 9:
                match, aliases = FRANGAS_IDENTITY, ["Demetrius Frangas"]
            add_army(affiliations, claims, row, index_ref, match)
            status = "requires_archival_review" if code == "992" else "occupation_only_found"
            action = f"Review Box {box} for {'the school or institution' if code == '992' else 'a named employer'} and the sequence between Army entry and OSS."
            count = 6 if row == 9 else 4
            notes.append(f"The reviewed civilian code {code} is a dated observation for {category}, not a named employer or exact service sequence.")
        if row == 42:
            identity = "high_confidence"
            match = "The indexed name and nonshared private identifier agree with the Army entry, whose civilian code has not been verified."
            action = "Review Box 249 and the original Army record for the civilian occupation and named employer; check later applicable Code No. 30 supplements before interpreting 958."
            count = 4
        if row == 7:
            status = "requires_archival_review"
            aliases = ["Joseph M. C. Franckenstein", "Joseph von Franckenstein"]
            timing = "The 87th Infantry service is documented before OSS, but no source reviewed proves that the regiment was his last assignment before OSS or names his last civilian employer."
            add_named(affiliations, claims, row, org="87th-infantry", source_name="87th Inf", role="U.S. Army infantry service",
                      relation="military_assignment", start="1943", end=None, precision="Regimental service documented in 1943; exact term unknown",
                      match=match, timing=timing,
                      statement="Joseph M. Franckenstein served in the 87th Mountain Infantry Regiment before joining the OSS.",
                      evidence="The Denver Public Library roster lists the 87th Infantry; the Mountain Troops study places him with that unit in 1943, and the NEH account sequences Mountain Infantry before OSS.",
                      sources=[index_ref, ref("army", context=True), ref("codes", "Physical p. 157, Code No. 70, Austrian nativity", True),
                               ref("fran-born", context=True), ref("fran-roster"), ref("fran-kiska"), ref("fran-neh"), ref("fran-ap", context=True)], quality=B)
            notes.append(timing)
            count = 9
            action = "Review Box 247 for exact Army-to-OSS chronology and last civilian employer; compare the two neighboring entries separately."
        if row == 8:
            identity = "high_confidence"
            match = "The distinctive exact name occurs in the original index and in an archival historian's identified list of wartime OSS personnel. The digitized enlistment file has no matching entry; this does not supply a pre-OSS chronology."
            count += 1
            claims.append(dict(key="b1064p154-franczyk-identity", person_id=pid, claim_type="identity",
                               claim_text="An archival historian also identifies Leonard Franczyk in the wartime OSS personnel researched for Yugoslavia.",
                               evidence_paraphrase="Waldemar Grabowski names Leonard Franczyk in a list of OSS personnel. The list does not identify his previous employer or the dates of recruitment.",
                               identity_match_assessment=match, temporal_assessment="Wartime OSS context only; not a pre-OSS service or employment claim.",
                               match_notes="This corroborates the identity only. No relationship is inferred from surname appearance or the article's national groupings.",
                               claim_confidence="high", source_quality=C, publication_status="published", sources=[index_ref, ref("franczyk")]))
        if row == 10:
            action = "Review both Box 247 Frangis entries for a school or unit and confirm the middle-initial relationship before any merge."
        if row == 24:
            status, identity, match = "documented_prewar_employer_found", "high_confidence", ESTELLE_IDENTITY
            add_named(affiliations, claims, row, org="nlrb", source_name="National Labor Relations Board", role="administrative assistant in the Secretary’s Office",
                      relation="employment", start=None, end=None, precision="Named in a report ordered printed December 1940; exact dates of appointment and exit unknown",
                      match=match, timing="This was a prewar civilian federal staff job; the evidence does not show it was the final civilian employer before OSS.",
                      statement="Estelle Frankfurter was an administrative assistant in the National Labor Relations Board’s Secretary’s Office before the war.",
                      evidence="The 1940 House committee report names her with that staff title; Cornell's NLRB finding aid independently records her participation in earlier Board work.",
                      sources=[index_ref, ref("nlrb"), ref("gross", context=True), ref("fis", context=True)], quality=A)
            add_named(affiliations, claims, row, org="fis", source_name="Foreign Information Service (FIS) of the Coordinator of Information (COI)",
                      role="research and memorandum preparation", relation="government_assignment", start="1941-12", end="1942-01",
                      precision="Months of two dated observations; not an employment term", match=match,
                      timing="Dated December 1941 and January 1942 work establishes this assignment before OSS was formed. The FIS function passed to OWI, and individual OSS entry or transfer dates remain unproven.",
                      statement="Estelle Frankfurter prepared research memoranda for the Coordinator of Information’s Foreign Information Service in 1941–1942.",
                      evidence="The Archives identifies her December 1941 memorandum as a FIS record, and a second item records her January 1942 report distribution. The official CIA history corroborates her COI recruitment for digesting information.",
                      sources=[index_ref, ref("fis"), ref("jan42"), ref("troy"), ref("owi", context=True)], quality=A)
            action = "Review Box 248 and RG 208 personnel records to date the OWI role and establish whether and when she transferred to an OSS assignment."
            count = 7
        if row in WITHHELD:
            reason, citations, quality = WITHHELD[row]
            reasons, rejected = reason, 1
            count += len(citations)
            claims.append(dict(key=f"b1064p154-row{row}-withheld", person_id=pid, claim_type="identity",
                               claim_text="A documentary lead remains below the publication threshold for the indexed entry.",
                               evidence_paraphrase=reason, identity_match_assessment="The required independent link to this specific index entry is missing.",
                               temporal_assessment="The sources do not establish a named pre-OSS employer for this index entry.",
                               match_notes="Keep the evidence for private comparison; do not copy an affiliation to the public profile.",
                               source_quality=quality, claim_confidence="low", publication_status="withheld_low_confidence",
                               sources=[ref(c) for c in citations]))
            if row == 43:
                action = "Compare Box 249 with the Elmo Roper project records; a direct assignment or biographical identifier is required."
            if row == 44:
                action = "Compare Box 249 with the University of Minnesota School of Agriculture publishing and personnel files."
        if row in {5, 13}:
            action = f"Review the original Box {box} personnel document for the missing names or national-service context; retain all printed fields."
        if row in SPECIFIC:
            notes.append(SPECIFIC[row])
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, name_variants=aliases,
                            research_status=status, manual_review_required=identity not in {"confirmed", "high_confidence"},
                            possible_duplicate_group=DUPLICATE_GROUP if row in {10, 11} else None,
                            archival_review_priority=priority, next_action=action))
        attempts.append(dict(key=f"b1064p154-row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'PDF p. 154 row {row}, Box {box}: "{name}" ("Office of Strategic Services" OR "World War II" OR obituary OR "1940"); {OFFICIAL_SCOPE}; "{name}" (employer OR occupation OR directory) ("1939" OR "1940" OR "1941" OR "1942")',
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery", started_at=started,
                             completed_at=completed, outcome="source_reviewed", sources_reviewed=count,
                             candidate_sources_rejected=rejected, rejection_reasons=reasons,
                             research_notes=" ".join(notes), next_action=action, attempt_number=1,
                             research_agent_version=VERSION))
    return dict(bundle_version="batch-1064-page154-v1", reviewer="Before OSS page 154 records review",
                sources=sources(), organizations=organizations(), affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
