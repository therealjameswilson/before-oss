"""Reviewed page 159 rows; four already reviewed profiles stay unchanged."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page159-fussell-galen-review_batch-1069_2026-11-29.json"
P = "b1069p159-"
C = "C_reputable_contemporary_or_scholarly"
COHORT = """1|0087248c-b536-5fa0-9404-80fc0dce25c9|Buford E Fussell|256
3|37f0b90a-fef6-5308-9d09-7c72198cf654|Ellis Fysal|256
4|53b65609-1229-5b81-9a8c-404b7947bbe6|Leonard W Gaabo|257
5|0361044f-fc2a-56ad-b5b1-2cc3985c8391|Richard W Gabel|257
6|203309ce-a2cc-5dfa-85e8-b3c5ffe404bf|Elizabeth C Gable|257
7|bd4c383c-96da-5182-9a49-fd0b13c72878|Lewis M Gable|257
8|b67eeeba-a115-5d25-875f-80397b315cf1|Charles H Gabriel|257
9|b2e1493a-d66a-5217-a64a-abdfd0ea08fc|Hugo Gabriel|257
10|fce65067-d067-575e-9122-1613ed808514|Daniel A Gabrielson|257
11|874ec870-9629-56f6-b2c0-9c4d1cadda25|Edith Gaciw|257
12|52a32cda-00cd-5b54-9c69-7983beb8be24|George E Gaddy|257
13|a7b27a28-f1cc-52f7-b0c5-658627b06e2b|John D Gaddy|257
14|cf9c7e50-993c-5c1f-98a3-85e862975814|Theress E Gaertner|257
16|7ea7182b-7997-537f-a5d4-0374c6f1f1f1|John P Gaffney|257
17|d0234e01-dade-554c-8799-c462f6558a5f|John S Gafos|257
18|d56f171b-7441-53e5-abbc-c651668c1c67|Erdene Gage|257
19|f5971fcc-d0f2-5d7f-95f3-1efcdec9f7a3|Willam D Gaglioti|257
20|53c6ebae-c8d4-5d06-824c-4303c55e4547|Frederick J Gagne|257
21|1e5a2790-ed93-5744-b5af-54ae59e16cb1|Gerald G Gagne|257
22|52747541-6f4d-5470-955e-859fe1b386dd|Henri L Gagne|257
23|224ca2e5-a2db-5765-833b-899671c6c515|Alfred E Gagnon|257
24|e8ac854d-0ed0-5c9e-ab87-0979314099fe|Clovis R Gagnon|257
25|8af435c7-1bbc-5235-9e7c-77734b5630eb|Doris B Gagnon|257
26|26ed8ba1-a5fb-59fc-b0df-ff0607ac5927|Mona B Gagnon|257
27|94bb99bc-c942-5b43-8df1-4c6f91439ad9|Raymond L Gaillaguet|257
28|8cffce55-347c-5d45-8f17-3c00f92dcd2e|Raymond Gaillarde|257
29|f9b5fa2a-2e19-518d-9e96-e72e03410296|Pierre Gaillardson|257
30|499ad6e6-f81e-5ec6-b47b-af35ffc6bf2f|Howard C Gaines|257
31|f7e64d8a-2f47-5235-9d50-ce26d4833225|John Gainor|257
32|4a774434-f386-5f53-a290-07c517a4f094|Peter Gaitz|257
33|bf5797fa-3cd5-501b-b9d7-8dfc7224adc6|Boleslaw Gajewski|257
34|d021bf5a-a7ad-5cbb-9ef7-c637bdc76861|Angelo F Galante|257
35|c540a63f-1b53-5c9e-8093-4a457023a227|Joseph A Galard|258
36|f036254a-39ca-576a-8ef2-6a65da6670e5|Ets Galassi|258
37|71f08712-bfe1-545d-87dc-4af7bcffda30|George J Galassi|258
38|ef8b86a9-8801-51e2-be72-60693273c46c|Peter J Galati|258
39|aecf2617-b109-576a-a7dc-cdd7dfe049e5|Clara Gale|258
41|01154fba-641e-5320-a9a0-c0c66ac2f03f|Hollis Gale|258
42|c6987ec6-dead-55e7-a8c8-53525d124e70|Laurence E Gale|258
43|957d6e54-48f5-5125-9fe9-af7eb4fd04d1|Mildred L Gale|258
45|4006f6ec-2ee1-5b2c-a6c9-01cbd436cb60|Stephen Galembush|258
46|7efea457-5a15-5a46-a42e-0880f1ddcea7|Mary Galen|258"""
ROWS = {int(row): (pid, name, box) for row, pid, name, box in
        (line.split("|") for line in COHORT.splitlines())}

ARMY = {
    1: ("1940-11-25", "105", "general office clerk", 171),
    4: ("1944-01-04", "992", "student", 304),
    13: ("1943-07-09", "415", "textile weaver", 173),
    17: ("1943-04-06", "228", "ship steward", 172),
    22: ("1943-03-24", "137", "stenographer or typist", 171),
    23: ("1943-02-11", "713", "manufacturing occupation, miscellaneous products", 174),
    37: ("1944-12-01", "992", "student", 304),
    38: ("1942-11-28", "170", "sales clerk", 171),
    42: ("1943-06-26", "992", "student", 304),
}
UNCERTAIN = {3, 6, 7, 8, 9, 11, 12, 14, 16, 18, 19, 21, 24, 25, 26, 28, 29, 30, 31, 35, 39, 41, 43, 46}
VARIANTS = {3: "Ellis Faisal", 14: "Therese E Gaertner", 19: "William D Gaglioti",
            21: "Gerald Gagné", 22: "Henri L Gagné", 28: "Raymond Gaillard", 33: "Bolesław Gajewski"}
NOTES = {
    1: "The prewar Army entry identifies a broad office-clerk occupation. It does not name a workplace.",
    3: "The Fysal spelling is preserved; Faisal is a discovery variant, not a correction or nationality inference.",
    4: "The Army student code provides no school, level or term.",
    5: "The accepted Army observation is dated January 1946, not a source for an earlier civilian role.",
    6: "Retain the C initial and keep Elizabeth separate from the adjacent Lewis Gable entry.",
    7: "A request for information in a blog comment supplies neither evidence of a London role nor a prior job. The indexed grade alone cannot establish the preceding assignment.",
    8: "Look for a second identifier before assigning any same-name publishing, music or military record.",
    9: "Same-name results outside the wartime context provide no identity bridge. No country or occupation inferred.",
    10: "The recorded corporal grade is a wartime lead, not an occupation or a branch assignment before OSS.",
    11: "Retain the original Gaciw spelling while seeking an independently identified early employer.",
    12: "The E initial does not settle which Gaddy military or civil lead belongs to the archived record.",
    13: "The 1943 Army record gives textile weaving but no mill or employer. A same-name unit roster does not date a predecessor.",
    14: "Preserve Theress as printed; related given-name spellings are leads only.",
    16: "Same-name naval records without the P initial and a second corroborating identifier cannot supply a role.",
    17: "The Army code identifies the ship-steward group, not a particular vessel, shipping company or Navy rating.",
    18: "Use the printed Erdene spelling when comparing archival or civil sources. No corroborated prior employer.",
    19: "The image prints Willam, while the Army candidate has William and a June 1946 date. Keep the candidate separate from any pre-OSS claim.",
    20: "The Army candidate's given name and surname materially disagree with the indexed person despite identifier equality. No occupation is transferred.",
    21: "Preserve Gerald G Gagne and check the accent variant without merging the three Gagne entries.",
    22: "The Army code gives the stenographer or typist group, not a place of work or a specifically named job.",
    23: "The group covers miscellaneous manufacturing products; the product and company are unknown.",
    24: "The indexed captain grade is not sufficient to attach same-name U.S. or Allied service or a prior assignment.",
    25: "The B initial does not establish a match with a same-name civilian listing.",
    26: "Do not transfer a namesake's earlier job from the same surname or initial; original personnel evidence is needed.",
    27: "Bryant College identifies his Class of 1941 accounting degree and holds his wartime OSS correspondence. Its employer reference is undated, and the college is not an employer.",
    28: "The original prints Gaillarde; keep this record separate from Raymond L. Gaillaguet and do not copy his education or job lead.",
    29: "Preserve Gaillardson rather than attaching evidence for a similar French surname.",
    30: "The C initial by itself cannot identify the wartime subject among same-name occupational and service leads.",
    31: "Do not silently change Gainor to Gaynor or assign a company from nearby newspaper or directory listings.",
    32: "The board records prior civilian work in Yugoslavia, OSS entry in May 1943 and Army induction in July 1943. The latter is not his pre-OSS assignment.",
    33: "The index's Polish Army note and sergeant grade document the indexed affiliation, not the dates of an earlier posting or civilian employer.",
    34: "The grade is a military clue but does not date an earlier assignment, let alone a trade or company.",
    35: "Use the first-lieutenant grade and original middle initial to distinguish the case from near matches and adjacent rows.",
    36: "The name and private identifier agree. Army code 999 does not support an occupation or a conclusion about unemployment.",
    37: "The Army student code names no institution; no Galassi family or adjacent profile link is assumed.",
    38: "The code is a sales-clerk group, not a named shop or any particular merchandise.",
    39: "Same-name government lists lack a chronological and index-specific link. Do not attach another Gale's record.",
    41: "Retain the printed given name and distinguish this entry from nearby Gale cases; no earlier employer was corroborated.",
    42: "The Army entry supports student status on that date, not a named school or military posting.",
    43: "The L initial and Box 258 must be independently corroborated; no adjacent Gale evidence is transferred.",
    45: "The Air Force Academy and Army Heritage archives name his wartime service material. The finding aids do not establish where he worked before OSS.",
    46: "A same-name music archive result does not identify the OSS subject or establish a pre-OSS institutional relationship.",
}

EXTRA = [
    ("bryant", "https://digitalcommons.bryant.edu/gaillaguet_war/", "Gaillaguet, Raymond L.",
     "Bryant University Library", "Bryant Digital Repository, Bryant College Goes to War", None,
     "Collection introduction, Class of 1941 accounting degree and wartime letters; employer not dated", B),
    ("letter", "https://digitalcommons.bryant.edu/gaillaguet_war/3/",
     "V-Mail Written by Raymond L. Gaillaguet to the Bryant College Service Club Dated July 5, 1944",
     "Raymond L. Gaillaguet", "Bryant University Library, Bryant Digital Repository", "1944-07-05",
     "Item 3, dated letter and wartime OSS identity context; no protected identifiers transcribed", A),
    ("board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full",
     "OSS Personnel Board minutes, Mediterranean theater, April-May 1944", "Office of Strategic Services Personnel Board",
     "Hoover Institution Library & Archives Digital Collections", "1944-05",
     "Entry LXXXI, PDF pp. 60–61, printed pp. 61–62, Peter Gaitz; identifier withheld", A),
    ("academy", "https://usafa.insigniails.com/Library/DigitalMedia/Finding%20Aid_MS%2053-Carpetbaggers%20492nd%20Bombardment%20Group343bb57db13f4bea8268ac9efbcc77a8.pdf",
     "Finding Aid, MS 53, Carpetbaggers, 492nd Bombardment Group", "U.S. Air Force Academy Library",
     "U.S. Air Force Academy Library, Special Collections", None,
     "Box 31, folder 1, Candidate for O.S.S. and the Rake-off Mission manuscript by Stephen Galembush", A),
    ("army-history", "https://www.armyheritage.org/wp-content/uploads/ref-bibs/subjects/Intelligence/WW2/Office%20of%20Strategic%20Services.pdf",
     "Office of Strategic Services: a working bibliography", "U.S. Army Heritage and Education Center",
     "U.S. Army Heritage and Education Center", None,
     "Stephen Galembush papers, WWII Miscellaneous Collection, wartime service described", A),
    ("gaddy-court", "https://www.archives.gov/atlanta/finding-aids/rg21-2591956",
     "RG 21: U.S. District Courts, Civil Case Files, Greensboro, North Carolina", "National Archives",
     "National Archives at Atlanta", None, "1952 case involving a John Gaddy; no middle initial or OSS linkage", A),
]
ORGS = [
    dict(key="bryant", canonical_name="Bryant College", historical_name="Bryant College",
         aliases=["Bryant University"], organization_type="business college", sector="academia_and_research",
         city="Providence", state_or_region="Rhode Island", country="United States",
         normalization_notes="Historic 1941 college name preserved; the current university houses the records. The connection is student status."),
    dict(key="map", canonical_name="Map Division of the Yugoslav Government", historical_name="Map Division of the Yugoslav Government",
         aliases=[], organization_type="government mapping office", sector="federal_government", country="Yugoslavia",
         normalization_notes="The office is named in the wartime record. No ministry, city, military component or modern successor is inferred."),
]


def ref(key, locator=None, context=False):
    return dict(source_key=P + key, locator_override=locator, support_type="context_only" if context else "supports")


def sources():
    records = [dict(base, key=P + key, locator=loc, access_date="2026-11-29")
               for base, key, loc in zip(official_sources(), ("index", "army", "tech", "codes"), (
                   "PDF p. 159, rows 1–46, compared to the rendered name column",
                   "ASNEF.FIN.DAT; reviewed candidate and observation data only",
                   "PDF pp. 44–46, name, date and civilian category fields",
                   "PDF pp. 171–174 and 304; reviewed full three-digit codes",
               ), strict=True)]
    records[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 256–258",
                      rights_notes="Protected identifiers withheld.")
    return records + [dict(source(P + key, *args), access_date="2026-11-29") for key, *args in EXTRA]


def claim(key, row, text, para, match, timing, quality, confidence, refs, *,
          kind="identity", aff_key=None, withheld=False):
    return dict(key=key, person_id=ROWS[row][0], claim_type=kind, affiliation_key=aff_key,
                claim_text=text, evidence_paraphrase=para, identity_match_assessment=match,
                temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                publication_status=("withheld_low_confidence" if withheld else
                                    "publish_qualified" if confidence == "medium" else "published"),
                match_notes=match, sources=refs)


def army_observation(row, index, match):
    when, code, label, page = ARMY[row]
    student = code == "992"
    key = f"{P}{row}-army"
    timing = "Date of the Army observation only. The earlier activity's tenure and the exact relation to OSS are not established."
    aff = dict(key=key, person_id=ROWS[row][0], role_title=label, occupation=None if student else label,
               relationship_type="student" if student else "unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    return aff, claim(key, row, f"The Army entry dated {when} records the civilian category {label}; no {'school' if student else 'employer'} is named.",
                      f"The full civilian code {code} corresponds to this category in the checked NARA code list.",
                      match, timing, A, "medium",
                      [index, ref("army", f"Dated entry {when}; identifier withheld"), ref("tech", context=True),
                       ref("codes", f"Code No. 30, physical p. {page}, code {code}")],
                      kind="other_pre_oss_affiliation" if student else "occupation", aff_key=key)


def documented_role(row, index, match):
    if row == 27:
        key, org, raw, rel, role, degree, end, country = (
            P + "student", "bryant", "Bryant College", "student", "accounting student", "accounting", "1941", "United States")
        quality, confidence, identity = B, "high", "high_confidence"
        timing = "The 1941 class year predates his dated wartime OSS correspondence. No employer or transfer is established by his education."
        statement = "Raymond L. Gaillaguet studied accounting at Bryant College, graduating in the Class of 1941."
        evidence = "The collection identifies the Bachelor of Science in Accounting and the same alumnus as the author of the wartime OSS letter."
        cites = [index, ref("bryant"), ref("letter", context=True)]
    else:
        key, org, raw, rel, role, degree, end, country = (
            P + "map", "map", "Map Division of the Yugoslav Government", "government_assignment",
            "head of the Map Division", "civil engineer", None, "Yugoslavia")
        quality, confidence, identity = A, "confirmed", "confirmed"
        timing = "The board describes civilian work separately from joining OSS in May 1943 and Army induction on July 5, 1943. It does not date the end of the map-office assignment or establish that it immediately preceded OSS."
        statement = "In civilian life, Peter Gaitz was a civil engineer and headed the Map Division of the Yugoslav Government."
        evidence = "The official board records the civilian office, occupation, and distinct subsequent OSS and Army dates."
        cites = [index, ref("board"), ref("army", "July 5, 1943, Army-entry date; identifier withheld", True)]
    affiliation = dict(key=key, person_id=ROWS[row][0], organization_key=org, organization_name_as_found=raw,
                       role_title=role, occupation=None if rel == "student" else degree, relationship_type=rel,
                       end_date=end, date_precision="Class year, no exact term" if row == 27 else "Dates of civilian tenure not established",
                       country=country, pre_oss_temporal_basis="documented_prewar", identity_confidence=identity,
                       claim_confidence=confidence, source_quality=quality, publication_status="published", research_notes=timing)
    return affiliation, claim(key, row, statement, evidence, match, timing, quality, confidence, cites,
                              kind="other_pre_oss_affiliation", aff_key=key)


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (pid, name, box) in ROWS.items():
        index = ref("index", f"PDF p. 159 row {row}, Box {box}; protected identifier withheld", True)
        identity = "ambiguous" if row in UNCERTAIN else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        count, match, reject, category = 1, None, None, {}
        note = NOTES.get(row, "No dated earlier role with a corroborating identity was found in the sources reviewed.")
        if row in ARMY or row in {5, 32, 36}:
            match = "The exact recorded name and nonshared private identifier agree between the original index and Army entry."
            identity = "high_confidence"
            count += 1
        if row in ARMY:
            aff, fact = army_observation(row, index, match)
            affiliations.append(aff)
            claims.append(fact)
            count += 2
            if ARMY[row][1] != "992":
                status = "occupation_only_found"
        if row == 5:
            status = "needs_temporal_review"
            reject = note
        if row in {19, 20}:
            match = reject = note
            count += 1
            if row == 20:
                identity, status = "conflicting", "conflicting_sources"
        if row == 27:
            identity, count = "high_confidence", 3
            match = "The unusual full name and L initial match Bryant's graduate entry and the dated letter from the OSS correspondent held in the same collection."
            reject = "The biographical employer reference is undated. It does not establish pre-OSS employment."
        if row == 32:
            identity, count = "confirmed", 3
            match = "The exact unusual name in the official OSS board matches the index and the original Army record. The July 5, 1943 Army-entry date corroborates the board separately."
            category = dict(personnel_category="enlisted_army_personnel", commissioned_officer=False)
        if row in {27, 32}:
            aff, fact = documented_role(row, index, match)
            affiliations.append(aff)
            claims.append(fact)
        if row == 45:
            identity, count = "high_confidence", 3
            match = "Two military archives independently describe material by or about the exact uncommon named OSS veteran."
            claims.append(claim(P + "galembush", row, "Two military collections describe Stephen Galembush's wartime OSS service.",
                                "The Air Force Academy catalogs his first-person manuscript and the Army Heritage Center lists related papers.",
                                match, "Wartime service, not a named earlier employer or Army-to-OSS transfer date.",
                                A, "high", [index, ref("academy"), ref("army-history")]))
        if row == 13:
            count += 1
            reject = "The unmatched 1952 case index entry has no middle initial or earlier job."
            claims.append(claim(P + "gaddy-withheld", row, "A separate case-list candidate lacks a verified identity and chronology.",
                                reject, "Same surname and given name but no connecting identifier.",
                                "The 1952 item is later than OSS.", A, "low", [ref("gaddy-court")], withheld=True))
        if row == 27:
            claims.append(claim(P + "gaillaguet-withheld", row, "An undated employer lead is not assigned before OSS.",
                                "Bryant mentions accounting work at Anchin Block & Anchin but supplies no dates for it.",
                                match, reject, B, "low", [ref("bryant")], kind="other_pre_oss_affiliation", withheld=True))
        if row == 32:
            status = "needs_temporal_review"
        if row in {7, 28, 36, 46}:
            reject = note
        action = f"Examine Box {box} for the dated earlier affiliation and the records needed to distinguish this person. {note}"
        if row == 32:
            action = "Check Box 257 for the end of the documented Yugoslav government assignment and whether any role intervened before May 1943."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            manual_review_required=identity not in {"confirmed", "high_confidence"},
                            archival_review_priority="critical" if row in UNCERTAIN or row == 20 else "high",
                            next_action=action, **category))
        variant = f' Search-only spelling: "{VARIANTS[row]}".' if row in VARIANTS else ""
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'PDF p. 159 row {row}, Box {box}: "{name}" with Office of Strategic Services, wartime, occupation and employment; '
                                         f'separate archives.gov, CIA Reading Room, LoC and GovInfo domain discovery.{variant}'),
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T00:55:45-05:00", completed_at="2026-11-29T01:00:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(reject is not None),
                             rejection_reasons=reject, research_notes=note + " Search listings alone are not a final source.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1069-page159-v1"))
    return dict(bundle_version="batch-1069-page159-v1", reviewer="Before OSS page 159 records review",
                sources=sources(), organizations=ORGS, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
