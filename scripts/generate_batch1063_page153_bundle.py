"""Reproducible evidence review of the remaining page 153 index entries."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1063_opening_bundle import ROOT, src

OUTPUT = ROOT / "research/evidence-page153-fowler-francis-review_batch-1063_2026-11-28.json"
VERSION = "before-oss-b1063-page153-v1"
OFFICIAL = "A_direct_official"
INSTITUTIONAL = "B_authoritative_institutional"

# The other three page rows were imported separately in the opening bundle.
COHORT = """1|f1154838-e134-5fe4-bcdd-8a6b76d42f2c|Alexander Fowler
2|ee68a9fa-44df-5d62-943c-73fdd799d7ad|Alice J Fowler
3|a8352af3-9890-5927-8520-73ffadb6ca34|Anne T Fowler
4|d1eed6f7-6544-5933-8da3-51caa62632e6|Mabel C Fowler
5|dccd2a72-1152-5cc7-99e5-46f39690847f|Mary B Fowler
6|daee4fb8-a157-5521-b4bd-037af9dd3eb0|Neal A Fowler
7|1bf023a1-5607-5855-b4e5-cd926d63a635|Oscar W Fowler
8|d70d7233-35ed-526b-a537-92c1bb5f7d70|Patricia R Fowler
9|ef2845b2-665d-599f-9022-5a7b5f786b21|Phillip T Fowler
10|920bb409-4dd5-532b-b297-206e130738f1|Robert A Fowler
11|b2916a13-a292-51f8-8ea2-b197454b4f81|Robert L Fowler
12|30e69d75-54ff-5247-a3f3-8b325b39fd9d|Roger L Fowler
13|afcd5e74-4d4e-5ed4-a814-e9154835931a|Stewart H Fowler
14|0173be1f-a21b-5725-a252-ceddc14703b3|Andrew L Fox
15|01b354df-d058-58a4-a367-36e266ae89b9|Audrey L Fox
17|da5f19c4-fd00-54e6-af7b-386a7fda452e|Cecilla Fox
18|7752c800-6cc8-5f00-ad58-1afb96694f14|Dora C Fox
19|03ab4f87-38f8-5afe-a396-8699ea873e0f|Harry R Fox
20|0251a0ef-fc2a-5896-aed2-297667109431|Henry L Fox
21|600660a7-ea92-5bc0-9521-0252781f9e79|Ida F Fox
22|c54ef6c7-ced1-52c0-8a1e-459719013c07|Jean A Fox
23|166e0229-5708-54f6-84ae-fb01eef7275c|John T Fox
24|408a0159-a72a-5fe5-960a-334a7534afd3|M A Fox
25|a54b81f3-6d2b-5faa-aeb0-17ef7567be3e|Stanley A Fox
26|c01a8191-6bad-5dab-8f7e-93a8df53b5c9|Ted L Fox
27|f1f632db-462b-5956-9627-8ad706ba78ab|William L Fox
28|744d2454-da69-5bb8-848a-813adecb2d8a|Charles E Fox Jr
29|1d0491de-0d32-5155-9a1c-4855862008db|Corbin C Fox Jr
30|396af8b4-5d92-56ac-9c79-a7f62e6cd4cb|Alice D Foy
31|e983e3f1-0132-541b-9953-1f6e277126fe|Robert E Foye
33|23eb5564-1e80-574f-81eb-5438d37effe5|Chris Fragos
34|3c4fe3c1-306b-5277-95ad-cea907906a50|Hugh D Frain
35|a0d0c476-9164-5a59-bc93-c5e8c8105d53|Herbert W Frake
37|b6d646d9-f7b8-5973-95ad-d459ed6083ed|Kenneth G Framsted
38|00eed3d1-c2f9-560c-9f8c-d4e5a9eed017|Leo Frances
39|f81f75c9-ce6e-5f62-8bf8-759b3436823d|Philip Frances
40|782ff882-cccb-5d34-a38d-c3e3b06b2940|Joseph M Franchenstein
41|069c9ecb-8724-5409-b619-58b7eb11138d|Audrey L Francis
42|ee10c42b-7d04-52bd-8ea1-7c985241a523|Charles J Francis
43|257f385f-27e7-5add-b2c7-962b9e175b03|H T Francis
44|4da68ee4-cfcb-54f3-a90d-5d64142999a9|John D Francis
45|cdb795ad-30f8-52d0-b14a-dab00093d34e|John E Francis
46|b4d2078d-ba9f-5c2e-a464-53ffd20093d8|Marjory G Francis"""
ROWS = {int(row): (person, name) for row, person, name in (line.split("|") for line in COHORT.splitlines())}

ARMY = {
    1: ("1942-08-07", "732", "construction occupation, not elsewhere classified", 174),
    6: ("1941-02-22", "003", "architect", 170),
    7: ("1943-02-12", "703", "aircraft construction occupation, not elsewhere classified", 174),
    9: ("1942-05-27", "902", "automobile manufacturing occupation, not elsewhere classified", 174),
    14: ("1943-04-24", "072", "retail manager", 171),
    23: ("1943-03-04", "149", "clerical or related occupation, not elsewhere classified", 171),
    28: ("1943-04-05", "402", "skilled bakery-products production occupation, not elsewhere classified", 173),
    29: ("1942-12-29", "137", "stenographer or typist", 171),
    31: ("1943-09-03", "066", "technician, except laboratory", 171),
    34: ("1944-04-18", "447", "photoengraver", 173),
    38: ("1943-02-05", "050", "laboratory technician or assistant", 171),
    39: ("1943-02-05", "050", "laboratory technician or assistant", 171),
    44: ("1943-11-10", "105", "general office clerk", 171),
}

SPECIFIC = {
    1: "The live Chronicling America request timed out. The index and Army source supplied the usable evidence.",
    10: "The eligible indexed identifier had no matching Army entry in the frozen file. Keep distinct from the adjacent Robert L Fowler index entry; middle initials differ.",
    11: "Keep distinct from the adjacent Robert A Fowler index entry; middle initials differ.",
    13: "The captioned rank can help distinguish the officer from other Stewart Fowler results. This identifier format was not tested in the Army enlistment file.",
    17: "Cecilla is the visually checked index spelling; Cecilia and Cecelia are search alternatives, not verified aliases.",
    24: "The index has initials only. An expansion of either initial is not supported.",
    38: "Same date and occupation as Philip Frances in the Army file; distinct names and identifiers do not establish a family relationship or common employer.",
    39: "The index prints T-3 in the middle-initial column. It is kept in the original field, not read as a middle name or used to change the rank classification. Do not merge with Leo Frances.",
    43: "The index has initials and a printed T-5 grade; use them for the archival pull without supplying an expanded name.",
    44: "Keep separate from the adjacent John E Francis index entry, which has a different initial.",
    45: "Keep separate from the adjacent John D Francis index entry, which has a different initial.",
}
DISCOVERY = {
    5: ("The National Register nomination names Mary B Fowler as a 1943 sculpture artist but gives no link to the Box 246 file. Do not assign the artist’s work to the index entry.", ("fowler-nps",)),
    23: ("A Defense POW/MIA Accounting Agency profile names another possible John T Fox; grade and name alone cannot establish identity. The documented Army-entry occupation uses a separate nonshared identifier match.", ("fox-dpaa",)),
    31: ("The fraternity roster and Maine veterans cemetery register identify a same-name Maine student. The residence code and birth year in the independently matched Army record do not agree with that lead. Do not attach the University of Maine to the index entry without evidence resolving the disagreement.", ("foye-rainbow", "foye-maine")),
    37: ("An Air Force historical roster names Kenneth G Framsted as a pilot trainee, Class 42-J, and a later Congressional Record entry names Kenneth Gerald Framsted. Neither item connects the pilot course to the indexed captain’s OSS reporting date or proves his prior assignment.", ("framsted-roster", "framsted-congress")),
}


def sources():
    locators = (
        "PDF p. 153, rows 1–46, and p. 154, similar Franckenstein entries; printed names checked against the rendered page",
        "ASNEF.FIN.DAT; nonshared private identifier comparisons for PDF page 153",
        "Physical pp. 44–46, fixed-width layout and Army-entry and civilian-occupation field definitions",
        "Physical pp. 170, 171, 173 and 174, Code No. 30 civilian occupations",
    )
    a = [dict(old, key=f"b1063-review-{key}", locator=locator)
         for old, key, locator in zip(prior_official_sources(), ("index", "army", "tech", "codes"), locators, strict=True)]
    a[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 246–247", rights_notes="Full protected identifiers withheld.")
    return a + [
        dict(src("fragos-letter", "https://www.elia.org.gr/userfiles/pdf_archieve/1943%207-1943%20Fragos%2C%20Christoforou%2C%20Dodecanese%2C%20Merchant%20Seamen%2C%20Spartacus%2C%20%5B44%20pgs%5D%20226-210-WN14333%20%28Admin%29.pdf",
                 "Chris Fragos to Lt. Col. Florimond Duke and April 1942 reports", "NARA RG 226; digitized by ELIA-MIET", "1942–1943", "Signed letter, July 19, 1943, pp. 1–2; signed reports, April 3 and April 13, 1942", "Chris Fragos", OFFICIAL),
             archival_identifier="RG 226, Entry 210, Box 369, WN14333", document_number="WN14333"),
        dict(src("fragos-context", "https://www.elia.org.gr/userfiles/pdf_archieve/1944%2010-2344%20OSS%2C%20Theofanides%2C%20Merchant%20Seamen%2C%20King%2C%20%5B7%20pgs%5D%20226-210-WN10850%20%28Admin%29.pdf",
                 "Chronology of OSS relations with the Greek Mercantile Marine", "NARA RG 226; digitized by ELIA-MIET", "1944-10-23", "Initial chronology, § 3 and § 8 (printed pp. 1–2); COI and recruitment of Chriss Frangos", "D. G. Stampados", OFFICIAL),
             archival_identifier="RG 226, Entry 210, WN10850", document_number="WN10850"),
        src("fragos-nara", "https://www.archives.gov/research/military/ww2/oss", "Records of the Office of Strategic Services", "National Archives", None, "Administrative history; creation of OSS in June 1942", quality=OFFICIAL),
        src("fragos-cia", "https://www.cia.gov/readingroom/docs/CIA-RDP91-00901R000100250001-2.pdf", "William J. Casey remarks on the OSS", "CIA FOIA Electronic Reading Room", None, "Greek OSS personnel discussion; names Chris Fragos", "William J. Casey", OFFICIAL),
        src("franckenstein-ap", "https://dailyiowan.lib.uiowa.edu/DI/1953/di1953-04-11.pdf", "U.S. Official Refuses To Accept Firing", "The Daily Iowan, University of Iowa archive", "1953-04-11", "Printed p. 6; opening paragraphs identify Joseph M. Franckenstein and his OSS service", "Associated Press"),
        src("franckenstein-neh", "https://www.neh.gov/humanities/2018/spring/feature/kay-boyle-knew-everyone-and-saw-it-all", "Kay Boyle Knew Everyone and Saw It All", "National Endowment for the Humanities", "2018", "Wartime chronology; Mountain Infantry before OSS", quality=INSTITUTIONAL),
        src("franckenstein-roster", "https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf", "Members of the 10th Mountain Division", "Denver Public Library, Western History and Genealogy", None, "Alphabetical roster, Franckenstein, Joseph M C; HQ 3rd, 87th Inf", quality=INSTITUTIONAL),
        src("fowler-nps", "https://npgallery.nps.gov/GetAsset/2dac624f-253f-4f2d-b202-d449042be9cc", "Rockwood Post Office National Register of Historic Places registration form", "National Park Service", None, "Section 8, p. 7; 1943 Newport News sculpture comparison", quality=OFFICIAL),
        src("fox-dpaa", "https://dpaa-mil.sites.crmforce.mil/dpaaProfilePrintable?id=a0Jt0000000XhWIEA0", "Casualty profile: John T. Fox", "Defense POW/MIA Accounting Agency", None, "Individual casualty profile; correlation not established", quality=OFFICIAL),
        src("foye-rainbow", "https://www.deltataudeltaarchive.com/wp-content/uploads/2011/11/1942-FEB_VOL-65_NO-2.pdf", "The Rainbow of Delta Tau Delta, February 1942", "Delta Tau Delta Archive", "1942-02", "Printed p. 110; Gamma Nu–Maine roster; distinct identity lead"),
        src("foye-maine", "https://www.maine.gov/megis/pdfs/cemeteries/Kennebec/Kennebec%20County.pdf", "Kennebec County veterans cemetery index", "State of Maine", None, "Maine Veterans Memorial Cemetery, Robert Ernest Foye entry; distinct identity lead", quality=OFFICIAL),
        src("framsted-roster", "https://www.airuniversity.af.edu/Portals/10/AFEHRI/documents/EnlistedPilots/WWIISSGTPILOTS.pdf", "WWII SSGT Pilots", "Air Force Historical Research Agency", None, "Printed p. 11, Kenneth G. Framsted, Class 42-J", quality=OFFICIAL),
        src("framsted-congress", "https://www.congress.gov/81/crecb/1950/04/14/GPO-CRECB-1950-pt4-12-1.pdf", "Congressional Record, April 14, 1950", "United States Congress", "1950-04-14", "Printed p. 5161; Kenneth Gerald Framsted in Air Force appointments", quality=OFFICIAL),
    ]


def organizations():
    return [
        dict(key="coi", organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338", canonical_name="Coordinator of Information",
             historical_name="Office of the Coordinator of Information", aliases=["COI"], organization_type="federal intelligence organization",
             sector="federal_government", city="Washington", state_or_region="District of Columbia", country="United States",
             active_dates="1941-1942", normalization_notes="Existing canonical predecessor organization reused; participation is not silently converted into formal employment."),
        dict(key="87th-infantry", canonical_name="87th Mountain Infantry Regiment", historical_name="87th Infantry Regiment",
             aliases=["87th Inf", "87th Mountain Infantry"], organization_type="Army infantry regiment", sector="military",
             country="United States", normalization_notes="The Denver Public Library roster abbreviates the regiment as 87th Inf. Battalion headquarters is not a separate employer."),
    ]


def citation(key, locator=None, context=False):
    return dict(source_key=key, locator_override=locator, support_type="context_only" if context else "supports")


def add_named(affs, claims, row, *, key, org, as_found, role, rel, date, end=None, precision,
              basis, identity, timing, statement, paraphrase, refs, quality, immediate=False):
    person, _ = ROWS[row]
    affs.append(dict(key=key, person_id=person, organization_key=org, organization_name_as_found=as_found,
                     role_title=role, relationship_type=rel, start_date=date, end_date=end, date_precision=precision,
                     immediate_pre_oss=immediate, pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                     claim_confidence="high", source_quality=quality, publication_status="published", research_notes=timing))
    claims.append(dict(key=key, person_id=person, affiliation_key=key,
                       claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                       claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=identity,
                       temporal_assessment=timing, match_notes=identity, claim_confidence="high", source_quality=quality,
                       publication_status="published", sources=refs))


def build_bundle():
    affs, claims, updates, attempts = [], [], [], []
    orgs = organizations()
    srcs = sources()
    source_quality = {s["key"]: s["source_quality"] for s in srcs}
    for row, (person, name) in ROWS.items():
        box = 246 if row <= 22 or row in {24, 28, 29, 30} else 247
        stem = f"b1063-review-row{row}"
        index_ref = citation("b1063-review-index", f"PDF p. 153 row {row}; private identifier withheld", True)
        status, priority, identity_status, identity, variants = "requires_archival_review", "high", None, None, None
        action = f"Review Box {box} for independent identifiers and a dated prior employer, institution, or military assignment."
        notes = ["Checked the original index and ran exact-name, official-domain, and dated occupation/directory discovery searches. No employer was assigned on the basis of a search result alone."]
        reviewed = 2 if row == 10 else 1  # Index plus exact Army key miss for row 10.
        rejected = 0
        reasons = None
        if row in ARMY:
            date, code, role, page = ARMY[row]
            identity_status = "high_confidence"
            identity = "Reviewed agreement of the printed name or compatible name form and a nonshared private identifier in the official Army record."
            timing = "The Army record dates the occupation observation at Army entry, not the beginning or end of the work, and does not establish the sequence relative to OSS."
            affs.append(dict(key=stem, person_id=person, role_title=role, occupation=role, relationship_type="unknown",
                             start_date=date, end_date=date, date_precision="Army-entry observation date only",
                             pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence=identity_status,
                             claim_confidence="medium", source_quality=OFFICIAL, publication_status="publish_qualified", research_notes=timing))
            claims.append(dict(key=stem, person_id=person, affiliation_key=stem, claim_type="occupation",
                               claim_text=f"The Army entry record dated {date} gives the category {role}. It identifies no employer.",
                               evidence_paraphrase=f"The Army record gives civilian occupation code {code}; the visually reviewed codebook defines it as {role}.",
                               identity_match_assessment=identity, temporal_assessment=timing,
                               match_notes="No named employer or immediate predecessor is inferred. " + SPECIFIC.get(row, ""),
                               claim_confidence="medium", source_quality=OFFICIAL, publication_status="publish_qualified",
                               sources=[index_ref, citation("b1063-review-army", f"Army entry dated {date}; private identifier withheld"),
                                        citation("b1063-review-tech", context=True), citation("b1063-review-codes", f"Code No. 30, physical p. {page}, occupation code {code}")]))
            status, reviewed = "occupation_only_found", 4
            notes.append(f"A nonshared Army record and visually checked code establish {role} on {date} as an Army-entry observation only.")
            action = f"Review Box {box} for the name of the civilian employer and for any intervening Army assignment before OSS."
        if row in DISCOVERY:
            reason, refs = DISCOVERY[row]
            notes.append(reason)
            reviewed += len(refs)
            reasons, rejected = reason, 1
            if row not in ARMY:
                status, priority = "needs_identity_review", "critical"
            claims.append(dict(key=f"{stem}-withheld", person_id=person, claim_type="identity",
                               claim_text="A documentary lead remains below the threshold for this public profile.",
                               evidence_paraphrase=reason, identity_match_assessment="The evidence reviewed does not supply the necessary index-to-document link for this lead.",
                               temporal_assessment="The dated lead is not evidence for the indexed person’s immediate pre-OSS sequence.",
                               match_notes="This is a private follow-up lead only.", claim_confidence="low",
                               source_quality=source_quality["b1063-" + refs[0]], publication_status="withheld_low_confidence",
                               sources=[citation("b1063-" + key) for key in refs]))
        if row == 33:
            identity_status = "high_confidence"
            variants = ["Chriss Frangos"]
            identity = "The uncommon exact name agrees between the index, the signed wartime reports to OSS officials, and a later CIA account. Stampados independently identifies Fragos, using the spelling Chriss Frangos, in the same recruiting chronology and Greek seamen assignment."
            timing = "The July 1943 letter puts the beginning approximately 17 months earlier; signed April 1942 reports corroborate activity before OSS was created. The organizational transition is dated, not an individual appointment or payroll event."
            paraphrase = "Fragos recalls joining about 17 months earlier. Stampados places Amoss’s recruitment of Fragos in early February 1942 and describes his assignment covering the Greek Seamen’s Union in New York. Signed April reports corroborate the assignment. The union was not shown to be his employer."
            add_named(affs, claims, row, key=stem, org="coi", as_found="Coordinator of Information", role="Greek section assignment",
                      rel="government_assignment", date="1942-02", end="1942-06", precision="Approximate beginning; end denotes the institutional transition, not an individual order",
                      basis="strongly_date_bounded", identity=identity, timing=timing,
                      statement="Chris Fragos’s early work for the Coordinator of Information preceded the creation of OSS in June 1942.",
                      paraphrase=paraphrase, refs=[index_ref, citation("b1063-fragos-letter"), citation("b1063-fragos-context"),
                                                   citation("b1063-fragos-nara", context=True), citation("b1063-fragos-cia", context=True)], quality=OFFICIAL, immediate=True)
            notes.extend((paraphrase, timing))
            reviewed = 5
            action = "Review Box 247 for formal appointment dates, exact transfer terms, and any last civilian employer before COI."
        if row == 40:
            status, priority = "needs_identity_review", "critical"
            identity_status, variants = "ambiguous", ["Franchenstein, Joseph M"]
            identity = "The next page has a separate Joseph M Franckenstein row in the same box with a different private identifier. A third similar name is indexed in Box 248. The evidence has not established which row represents the documented Mountain Infantry veteran, or whether these rows represent the same person."
            timing = "The sources date the order of service for their subject, not for each individual index entry. They do not establish a direct transfer from the regiment."
            paraphrase = "The Denver Public Library roster places Joseph M. C. Franckenstein in the 87th Infantry, and the NEH account places Mountain Infantry before his OSS service."
            # Keep a reproducible private lead; reimport also supersedes the initial
            # staging inference before any publication. Never reassign its person ID.
            affs.append(dict(key=stem, person_id=person, organization_key="87th-infantry", organization_name_as_found="87th Inf",
                             role_title="U.S. Army infantry service", relationship_type="military_assignment",
                             pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence=identity_status,
                             claim_confidence="low", publication_status="withheld_low_confidence", source_quality=INSTITUTIONAL,
                             research_notes=identity))
            claims.append(dict(key=stem, person_id=person, affiliation_key=stem, claim_type="identity",
                               claim_text="The infantry biography is withheld pending an index-to-personnel-file link.",
                               evidence_paraphrase=paraphrase, identity_match_assessment=identity, temporal_assessment=timing,
                               match_notes=identity, claim_confidence="low", source_quality=INSTITUTIONAL,
                               publication_status="withheld_low_confidence", sources=[index_ref,
                                   citation("b1063-franckenstein-ap", context=True), citation("b1063-franckenstein-neh"),
                                   citation("b1063-franckenstein-roster")]))
            notes.extend((identity, paraphrase, timing))
            reviewed = 4
            action = "Compare both Box 247 index entries and the Box 248 entry against an original signed personnel or military record. Retain the printed spellings and do not share a biography across rows."
        if row in {24, 43}:
            status, priority = "needs_identity_review", "critical"
        if row in SPECIFIC:
            notes.append(SPECIFIC[row])
        updates.append(dict(person_id=person, identity_status=identity_status, identity_evidence=identity,
                            name_variants=variants, replace_name_variants=row == 40, research_status=status,
                            manual_review_required=identity_status in {None, "ambiguous"},
                            archival_review_priority=priority, next_action=action))
        attempts.append(dict(key=stem, person_id=person, source_adapter="manual_primary_source_review",
                             query_text=f'PDF p. 153 row {row}, Box {box}; "{name}" (OSS OR wartime OR obituary); official NARA/CIA/LoC domain checks; "{name}" (employer OR occupation OR directory) ("1940" OR "1941" OR "1942")',
                             query_variant_type="page_cohort_exact_name_official_and_occupation_discovery",
                             started_at="2026-11-28T22:50:00-05:00", completed_at="2026-11-28T23:01:00-05:00",
                             outcome="source_reviewed", sources_reviewed=reviewed, candidate_sources_rejected=rejected,
                             rejection_reasons=reasons, research_notes=" ".join(notes), next_action=action,
                             attempt_number=2 if row == 1 else 1, research_agent_version=VERSION))
    return dict(bundle_version="batch-1063-page153-v1", reviewer="Before OSS page 153 source review",
                sources=srcs, organizations=orgs, affiliations=affs, claims=claims, person_updates=updates,
                research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
