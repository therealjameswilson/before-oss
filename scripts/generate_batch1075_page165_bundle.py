"""Page 165 remaining first reviews and a separate Army follow-up for row 31."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page165-gelman-georgia-review_batch-1075_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1075.csv"
P = "b1075p165-"
C = "C_reputable_contemporary_or_scholarly"
REVIEW = """1|f1a40b01-6fdd-5344-aa94-64a213855a9c|David Gelman|266|I|The indexed name lacks a middle initial. Same-name records did not independently identify a dated job for Box 266; do not combine it with the preceding Bernard Gelman entry.
2|11f3c66f-8aa1-57fb-a5fb-f40f2d07284b|John R Geltz|266|O|The matched 1941 entry gives an insurance clerk category. A 1969 Pittsburgh National Bank roster is not evidence of wartime employment or a particular insurance employer.
3|2ef57a33-6e77-5d9b-8227-243889d3c964|Anthony V Gemmo|266|C|The private identifier points to a materially different Army name, Nicholas D. Piccinini. No occupation is transferred.
4|1f784c2d-aced-5ea8-a6f3-b2b8bc1fa0c1|Stanley F Gemski|266|I|Retain the printed F initial. The wartime casualty source under Stanley E. Gemski does not establish a link or an earlier role for the indexed person.
6|3e712089-e1df-5ddc-99fa-701dbd343709|Joseph F Genco|266|I|Keep Joseph F. separate from Joseph S. The adjacent S initial Army match cannot substantiate the F initial's role.
7|a0bd6492-99b5-5596-a899-d9933d69ab73|Joseph S Genco|266|O|The 1943 category is checker. The code does not distinguish the workplace or type of checking. Joseph F. remains separate.
8|0ac25a41-e26a-527e-9d4c-2b2302440d96|Salvatore Genco|266|I|The printed short identifier and no middle initial leave namesakes unresolved. No named earlier employer or military assignment is established.
9|60d186ae-4427-51b8-9689-05d07a4f5ced|Albert Genest|267|O|The 1943 entry adds an A initial and records a broad transportation-equipment manufacturing group. Do not infer an individual shop, employer, or shipyard.
10|87fc20ec-69df-573a-9246-a2faba353d7f|Neva M Gengelbach|267|I|A 1933 Los Angeles directory transcription names Neva Gengelbach as a stenographer. Its entry lacks M and a wartime link, so the job and employer are unassigned. Check Box 267 before using the directory.
13|51cc4d29-e3ba-563e-bf17-6f9957038e05|Alphonse N Genin|267|I|Preserve the N initial. Accessible French and US wartime leads did not independently substantiate the identity or occupation.
14|99b410f3-8be8-52c8-b241-fc5679b6fc8d|Charles J Gennerich|267|A|The May 1944 OSS headquarters note and the veterans memorial corroborate the indexed lieutenant. They do not establish his previous unit or workplace.
15|ceea29d8-ce66-57fb-bd11-e8db6e4f82c8|Elizabeth M Gensle|267|I|Original Gensle spelling and M initial were checked. Alternate Gensler or other Gensle entries do not corroborate an earlier role.
16|779b2ab0-7b16-5ef1-8b07-465cc2c843d0|Nicholas Gentile|267|O|The 1941 Army entry gives motor-vehicle mechanic or repair worker. A similarly named biography without the same military linkage was not used.
17|d7740e77-3291-5f18-ba7f-a2091492570d|Raffaello Gentile|267|I|The uncommon given name was retained. Similar Italian wartime records do not establish which person or a dated predecessor; nationality is not inferred.
18|fc15b298-a089-5218-b36a-a204d3c628a2|Walter G Gentile|267|O|The 1943 Army category covers social and welfare workers without naming an organization, employer, exact specialty, or location.
19|cb9f3c01-d6e2-50e7-9186-91eea1449082|Mary A Gentis|267|I|Retain the A initial. Same-surname directories and local records do not connect an earlier workplace to this file.
20|6d7955dd-eb09-56d4-8af2-f331dbe798c3|David R Gentle|267|O|The 1943 entry combines filling-station and parking-lot attendants. It does not establish which role applied and names no oil or parking company.
21|3d6b2733-c8b1-50aa-bd10-a4a2f26729c3|Lewis R Gentle|267|I|The R initial and differently formatted service field must be corroborated with original personnel records. Same-surname roles did not establish earlier work.
22|c4a7d0f4-37c4-5967-ba8e-26f3e27f7130|Claude D Gentry Jr.|267|O|The matched 1942 record gives student status and retains the junior suffix. It does not identify a school or any employment.
23|d9102701-42f8-527f-8842-7829800eb8d7|Constantine G Geolas|267|A|A later memorial account corroborates a similar full name and wartime chronology, but does not establish an earlier job or Army-to-OSS sequence. Preserve the G initial and technical-sergeant grade.
24|81822940-8725-58b8-8cba-cdb7fb08010e|Tom P Georgalos|267|O|The matched 1943 Army entry lists student; OSS-era rosters independently name him. No school, merchant-marine occupation, or individually documented 122nd Infantry transfer is established.
25|f626e027-3983-5994-8880-8222ff750134|Albert J George|267|I|No period source independently reconciled the Albert J. namesakes with a dated role in Box 267. Retain the J initial.
26|5e064729-4f29-5de3-8a24-90ec7d33e492|Alexander L George|267|I|Stanford-related and scholarly sources document an identically named analyst at the Federal Communications Commission in 1942–44, but lack a folder or wartime link to this otherwise sparse OSS row. The role is not assigned.
27|dcb12fd7-e770-544d-8e59-820ef31c4eba|Andrew L George|267|O|The Army entry gives a general managers and officials category. The memorial links the name to a wartime group but cannot identify his earlier business, exact role, or military unit.
28|ca87acd5-eb98-5760-bcaf-29366bc455ce|Aubrey L George|267|I|Retain the L initial. Similar veteran listings did not independently match the typed index record to an earlier occupation or employer.
29|5f3af4dd-828f-5944-9f71-dc8a32246453|Constantine George|267|I|Neither the Constantine G. Geolas lead nor other George entries can be attached to this row. The similar given name does not prove a variant.
30|e031a0fc-35c9-55f3-8913-6fa8b469d331|David George|267|I|The uninitialed name has multiple potential matches. No additional wartime identifier or earlier employer tied the leads to Box 267.
31|858dafc5-02bc-5660-a2f3-1027fdc6e0af|George A George|267|A|The nonshared Army field and full initials corroborate the 1942 meatcutting category for this index row. The previous narrative linkage under George Georges remains probable and is not promoted.
32|cfa7e64e-4c87-53f4-a1e8-653ab2686760|Harry L George|267|O|The 1942 Army category is actor or actress. No theatre, studio, booking agency, employment contract, or exact professional credit is named.
33|025b3674-b956-53d1-8424-2e0cd18a57f7|Howard L George|267|I|No corroborated earlier name or job matched the L initial and indexed field. Do not import a role from another Howard George.
34|39165cdf-5505-5522-ac5b-3c0c8e83882e|Joseph H George|267|O|The 1942 Army entry gives the accountants and auditors category. It does not name a firm, occupation subtype, or employer.
35|0224fae1-a264-5687-adc5-c3c095ddb1e2|Lloyd W George|267|I|The W initial distinguishes this filing from similar George entries. Public searches did not corroborate an earlier role.
36|5ba2a581-659b-56c8-8f33-6e50b427f937|Margaret George|268|I|The name is common and the index lacks a middle initial; no same-name wartime or later career had enough corroboration.
37|03a82f33-431c-594c-a46b-d8718bfc4a1f|Michael P George|268|I|Retain the P initial and captain grade as independent clues. Neither one determines a particular military branch, civilian employer, or earlier assignment.
38|749c79a2-74a1-57c7-affd-039800b4e6cd|Roy L George|268|A|The matching Army name makes the entry usable for identity, but code 999 does not establish occupation, unemployment, or retirement.
39|bcd32c06-d8af-5dec-8729-57809608fa53|William L George|268|I|The L initial is not corroborated by records for similarly named William Georges. Keep the files separate and assign no earlier occupation.
40|6c199f9a-bbed-5115-a344-3991f0687a78|Willis D George|268|I|Keep the D initial and T-3 grade. The previously reviewed Willis S. Georgia Jr. evidence is unrelated and cannot be transferred.
41|0c6d14d2-a0e7-5489-8464-be73d0ddbeb5|Fred J George Jr.|267|I|Preserve Fred J. George and the junior suffix. Later directory namesakes or entries with a different initial are not earlier employment evidence.
42|07109be9-cdb7-5e7d-ad9f-841ac3ea8f7e|Nick W Georges|268|O|The 1942 Army category is waiting service outside a private family. It does not identify the restaurant, hotel, staff title, or employer.
43|7bed4be1-cac9-5dbd-b3e8-9fb1f8df13c2|Ray Georges|268|C|The printed Ray Georges and Isisdoros Georgitsis entries share a protected field. The Army name reads Isidoros Georgitsis; a memorial separately lists Raymond E. Georges. No alias, occupation, or merger is authorized.
44|92cd3f87-16a6-5ed8-81b2-832080548fad|William Georges|268|I|A memorial names William Georges in a wartime group. That context is only a lead for this row; pharmacy and other same-name jobs were not attributed.
45|1b68484d-45f8-523f-8edc-24e5f4f31dc2|Cristos D Georgia|268|O|The 1943 Army category is cooking outside private households. It names no restaurant, employer, or culinary specialty."""
ROWS = {int(n): (pid, name, box, code, note) for n, pid, name, box, code, note in
        (line.split("|", 5) for line in REVIEW.splitlines())}
STATUSES = {"A": "requires_archival_review", "I": "needs_identity_review",
            "O": "occupation_only_found", "C": "conflicting_sources"}
ARMY = {
    2: ("1941-08-19", "108", "insurance clerk (not elsewhere classified)", 171),
    7: ("1943-02-25", "103", "checker", 171),
    9: ("1943-02-25", "905", "worker building transportation equipment other than automobiles or aircraft", 174),
    16: ("1941-02-03", "781", "motor-vehicle mechanic or repair worker", 175),
    18: ("1943-05-22", "027", "social or welfare worker", 171),
    20: ("1943-01-05", "760", "filling-station or parking-lot attendant", 174),
    22: ("1942-09-24", "992", "student", 304),
    24: ("1943-03-10", "992", "student", 304),
    27: ("1943-05-22", "097", "manager or official (not elsewhere classified)", 171),
    31: ("1942-02-06", "758", "meatcutter outside slaughtering and packing houses", 174),
    32: ("1942-07-17", "002", "actor or actress", 175),
    34: ("1942-01-23", "001", "accountant or auditor", 170),
    42: ("1942-12-10", "227", "waiter or waitress outside private households", 172),
    45: ("1943-02-10", "226", "cook outside private households", 172),
}
ARMY_DECISIONS = (
    (2, "4618d03f-676b-55d1-904e-7a72a4a25f1a", "accepted"),
    (3, "9015f15c-e149-563c-b892-b16c44418d16", "conflicting"),
    (7, "370be035-46d2-51af-9d6d-f2df698c0aba", "accepted"),
    (9, "a95a2af2-59f7-508e-9c62-3ffb3677db68", "accepted"),
    (16, "05935f26-cd2b-5fa4-98d7-b42199539e6a", "accepted"),
    (18, "9226c7ad-00ef-5b01-9110-2a70c8006241", "accepted"),
    (20, "1bc61101-ba90-5e3b-8b05-484663209981", "accepted"),
    (22, "055e1541-799b-5348-adbf-163de9dd08ab", "accepted"),
    (24, "7f0dd3d5-a1b3-5a51-affb-08349c70ef0c", "accepted"),
    (27, "7567f75a-dd7f-55ff-9b9f-504984423e38", "accepted"),
    (31, "5fc90521-f605-54bd-8553-67ada7471492", "accepted"),
    (32, "f20df53a-5cd1-5079-b69f-c4a76f8f9fa8", "accepted"),
    (34, "2a41c9d3-b930-5f4f-ac52-b7a5657d22f0", "accepted"),
    (38, "54f39541-94ec-522b-8964-434e0f902243", "accepted"),
    (42, "89892c35-f742-5453-9345-ec3152cf87c3", "accepted"),
    (43, "2cb09623-e9a8-5abc-912b-2da7c761893f", "conflicting"),
    (45, "5b56c49f-5efb-56db-908f-2a67d670a94a", "accepted"),
)
AGREES = {n for n, _, decision in ARMY_DECISIONS if decision == "accepted"}
VARIANTS = {3: "Anthony V. Gemmo", 4: "Stanley F. Gemski", 6: "Joseph F. Genco",
            10: "Neva Gengelbach", 14: "Charles J. Gennerich", 15: "Elizabeth M. Gensler",
            22: "Claude D. Gentry Jr.", 23: "Constantine G. Geolas", 24: "Tom P. Georgalos",
            26: "Alexander L. Givargis", 31: "George Georges", 41: "Fred J. George Jr.",
            43: "Raymond E. Georges", 45: "Christos D. Georgia"}


def ref(slug, locator=None, support="supports"):
    return dict(source_key=P + slug, locator_override=locator, support_type=support)


def sources():
    entries = [dict(base, key=P + slug, locator=locator, access_date="2026-11-29")
               for base, slug, locator in zip(official_sources(), ("index", "army", "tech", "codes"), (
                   "PDF p. 165, name, middle initial, rank and suffix visually checked; p. 166 row 4 reviewed as the separate shared-identifier filing",
                   "ASNEF.FIN.DAT; private matching for the relevant Box 266–268 entries",
                   "PDF physical pp. 44–46; date, name and civilian occupational fields",
                   "Code No. 30, PDF physical pp. 170–175 and 304; selected full occupational and student categories",
               ), strict=True)]
    entries[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 266–268",
                      rights_notes="Protected identifiers withheld. No indexed row deduplicated.")
    extra = (
        ("memorial", "https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=2",
         "Monument to the Greek/US Operational Group, roster and inscription", "American War Memorials Overseas",
         "American War Memorials Overseas", None, "Roster inscription and person index; Tom P. Georgalos, Andrew L. George, Raymond E. Georges and William Georges", C),
        ("cassotis", "https://www.anamniseis.net/dodekanisioi-sto-elliniko-tagma-tis-amerikis-kai-sto-office-of-strategic-services/",
         "Dodecanese in the Greek Battalion and the Office of Strategic Services", "Manolis Cassotis",
         "Anamniseis", "2023-05-22", "Group IV roster: S/Sgt. Tom P. Georgalos; separate general account of the 122nd Infantry Battalion", C),
        ("gennerich-memo", "https://www.archives.gov/files/research/jfk/releases/104-10165-10143.pdf",
         "2677th Headquarters Company (OSS), memorandum from David C. Crockett to Robert Hayden Alcorn",
         "David C. Crockett, Office of Strategic Services", "National Archives and Records Administration",
         "1944-05-24", "JFK release 104-10165-10143; memorandum first page, list of endorsed checks: Lt. Charles J. Gennerich", A),
        ("gennerich-plaque", "https://soledadmemorial.org/plaques/first-lieutenant-charles-gennerich/",
         "First Lieutenant Charles Gennerich", "Mt. Soledad National Veterans Memorial",
         "Mt. Soledad National Veterans Memorial", None, "Plaque AA, side 1, row 6, no. 13; WWII Army grade and Jedburgh affiliation", C),
    )
    entries.extend(dict(source(P + slug, *args), access_date="2026-11-29") for slug, *args in extra)
    return entries


def index_ref(row):
    box = ROWS[row][2]
    locator = f"PDF p. 165, row {row}, Box {box}; protected field withheld"
    if row == 43:
        locator += "; compare the separate Isisdoros Georgitsis filing on p. 166, row 4"
    return ref("index", locator, "context_only")


def army_match(row):
    if row == 9:
        return "The nonshared protected identifier and the Army surname and given name agree. The Army record supplies A, which is not printed in this index row."
    if row == 31:
        return "The nonshared protected field and the full indexed name with A agree. This Army link does not confirm the earlier probable association with the separate narrative spelling George Georges."
    return "The nonshared protected identifier and the Army name agree with the printed index."


GENNERICH = "The wartime OSS memorandum names Lieutenant Charles J. Gennerich; the memorial independently confirms Charles Gennerich's Army first-lieutenant rank and wartime service. This agrees with the name, initial and rank on the original index."
RAY = "Ray Georges's protected identifier also appears in the separately indexed Isisdoros Georgitsis row on page 166. The Army name is Isidoros Georgitsis. A separate Greek/US Operational Group memorial lists Raymond E. Georges. No document reviewed reconciles the names or shows which OSS filing should receive the Army role."


def claim(row, slug, assertion, narrative, match, timing, confidence, quality, refs, kind, affiliation=None):
    return dict(key=P + slug, person_id=ROWS[row][0], claim_type=kind, affiliation_key=affiliation,
                claim_text=assertion, evidence_paraphrase=narrative, identity_match_assessment=match,
                temporal_assessment=timing, match_notes=match, claim_confidence=confidence, source_quality=quality,
                publication_status={"medium": "publish_qualified", "high": "published", "conflicting": "conflicting"}[confidence],
                sources=[index_ref(row), *refs])


def occupation(row):
    when, code, category, page = ARMY[row]
    key = f"{row}-army"
    timing = "This is the Army-entry observation date, not the dates of employment, schooling, or transfer into OSS. The code names no organization."
    evidence = [ref("army", f"Entry dated {when}; protected field withheld"), ref("tech", support="context_only"),
                ref("codes", f"Code No. 30, physical PDF p. {page}, category {code}")]
    if row in {24, 27}:
        evidence.append(ref("memorial", support="context_only"))
    if row == 24:
        evidence.append(ref("cassotis", support="context_only"))
    aff = dict(key=P + key, person_id=ROWS[row][0], role_title=category, occupation=category,
               relationship_type="student" if code == "992" else "unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    text = f"The Army entry dated {when} records the civilian category {category}."
    para = f"The historical code {code} establishes the listed category, not a named workplace, school or exact duty."
    return aff, claim(row, key, text, para, army_match(row), timing, "medium", A, evidence, "occupation", P + key)


def build_bundle():
    affiliations, claims = map(list, zip(*(occupation(n) for n in ARMY), strict=True))
    claims.extend([
        claim(3, "gemmo-conflict", "The protected field on the Anthony V. Gemmo row matches a different name in the Army file.",
              "No source reviewed links the conflicting Army name to the indexed person.",
              ROWS[3][4], "No Army occupation or assignment is transferred.", "conflicting", A,
              [ref("army", "Conflicting private match; protected field withheld")], "identity"),
        claim(14, "gennerich-identity", "Wartime records identify Charles J. Gennerich as a lieutenant in OSS.",
              "An OSS headquarters memorandum identifies Lieutenant Gennerich in May 1944. The veterans memorial independently gives his Army first-lieutenant grade and Jedburgh wartime service.",
              GENNERICH, "OSS-era evidence only. It does not establish a preceding military unit, civilian job, or date of entry into OSS.", "high", A,
              [ref("gennerich-memo"), ref("gennerich-plaque")], "identity"),
        claim(43, "georges-conflict", "The Ray Georges and Isisdoros Georgitsis filings share a protected identifier; their relationship is unresolved.",
              "The Army record uses a form of the Georgitsis name, while a memorial lists Raymond E. Georges in the OSS-era Greek/US Operational Group.",
              RAY, "The conflict concerns identity and attribution. No pre-OSS employment or entry date is assigned.", "conflicting", A,
              [ref("army"), ref("memorial", support="context_only")], "identity"),
        claim(44, "william-georges-lead", "A memorial roster lists William Georges in the wartime Greek/US Operational Group.",
              "The inscribed roster supplies the exact name but no second individual identifier that can be checked against this personnel index row.",
              "The name and wartime context make this plausible, but the match is not confirmed.", "No pre-OSS workplace, occupation, group transfer or chronology is established.",
              "medium", C, [ref("memorial")], "identity"),
    ])
    updates, attempts = [], []
    matching = {14: GENNERICH, 43: RAY}
    specific = {
        10: "Compare Box 267 with the 1933 Los Angeles directory material transcribed in the Millennium Hollywood Draft EIR, Appendix A, before assigning the stenography lead.",
        14: "Seek Box 267 and the reported British SOE file reference HS 9/576/4, catalogue C9141611, for enlistment and pre-OSS assignment evidence.",
        24: "Look for individual school and 122nd Infantry Battalion orders; the unit recruitment history is not a personal transfer record.",
        26: "Compare payroll or biographical documents in Box 267 with the early CV discussed by the LSE Press collection Dead Men's Propaganda, chapter 5.",
        31: "Retain the probable George Georges narrative identity. Check Box 267 and a dated civil directory to identify the employer behind the Army occupation entry.",
        43: "Compare the separate 165/43 and 166/4 folders and originals before using the shared identifier, distinguishing nickname, alias, duplication and clerical error.",
        44: "Find an independent service or folder identifier before associating the memorial name or any earlier occupation with the index row.",
    }
    sources_reviewed = {3: 2, 10: 2, 14: 3, 24: 6, 26: 2, 27: 5, 31: 5, 38: 2, 43: 4, 44: 2}
    rejected = {1, 2, 3, 4, 6, 8, 10, 13, 15, 17, 19, 21, 23, 25, 26, 28, 29, 30, 33, 35, 36, 37, 38, 39, 40, 41, 43, 44}
    for row, (pid, name, box, code, note) in ROWS.items():
        identity = ("high_confidence" if row in AGREES or row == 14 else
                    "conflicting" if code == "C" else "probable" if row == 44 else
                    "ambiguous" if code == "I" else None)
        identity_note = matching.get(row, army_match(row) if row in AGREES else note if row in {3, 10, 26, 44} else None)
        priority = "critical" if code in "IC" else "high"
        action = specific.get(row, f"Check Box {box} against a dated directory, roster, or other original evidence of the preceding affiliation.")
        if row != 31:
            updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=identity_note,
                                name_variants=["Albert A. Genest"] if row == 9 else None,
                                research_status=STATUSES[code], archival_review_priority=priority,
                                manual_review_required=identity != "high_confidence", next_action=action))
        # Row 31 intentionally retains the earlier profile disposition and identity finding.
        if row == 31:
            queries = "Recheck the recorded probable George Georges narrative match against the printed page 165 row and its separate nonshared Army linkage; interpret the Army occupation against the codebook."
        else:
            queries = (f'PDF p. 165 row {row}, Box {box}: "{name}" with OSS, wartime, employment, biography and occupation; '
                       f'official domain checks at NARA, CIA, GovInfo and the Library of Congress; targeted variant "{VARIANTS.get(row, name)}" where indicated.')
        attempts.append(dict(key=P + f"row{row}", person_id=pid,
                             source_adapter="manual_primary_source_review", query_text=queries,
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T02:42:56-05:00", completed_at="2026-11-29T02:47:30-05:00",
                             outcome="source_reviewed", sources_reviewed=sources_reviewed.get(row, 4 if row in ARMY else 1),
                             candidate_sources_rejected=int(row in rejected), rejection_reasons=note if row in rejected else None,
                             research_notes=note, next_action=action, attempt_number=2 if row == 31 else 1,
                             research_agent_version="before-oss-b1075-page165-v1"))
    return dict(bundle_version="batch-1075-page165-v1", reviewer="Before OSS page 165 records review",
                sources=sources(), organizations=[], affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


def write_decisions():
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, candidate, decision in ARMY_DECISIONS:
            writer.writerow(("candidate_match", candidate, decision, f"PDF p. 165 row {row}: {ROWS[row][4]}",
                             "Before OSS page 165 reviewer", "army-page165-v1"))


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_decisions()
