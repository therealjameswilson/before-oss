"""Evidence from the remaining 43 people on index page 160."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page160-galentine-gallos-review_batch-1070_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1070.csv"
P = "b1070p160-"
COHORT = """2|42d78cfa-b0b4-50ad-962b-66570e84d328|Roy E Galentine|258
3|61d1a82e-032d-5f9a-ba1d-284299764778|Stefan Galfi|258
4|a94de1df-ee92-5a83-b446-f60e0aa7c15f|Alfred A Galiano|258
5|23eab84d-eaee-5670-98f2-6f1c44124f9c|Albert M Galinelli|258
6|1da7c8d1-5828-5820-9a88-7acae7138723|William J Galione|258
8|f7fef047-a808-5133-bd90-b6e9f575ccff|Louis J Gall|257
9|c04bc560-ac1f-5b1b-b828-6ea8f26587e4|Joseph W Galla|258
10|7d661a2f-276b-53e5-a97a-173fc1e45f98|Fay K Gallagher|259
11|3c8dfa3e-e699-5bfb-8a31-e663cf9613d0|Fay K Gallagher|258
12|2a65401f-d025-5148-92a3-f2b35f8a66fc|George A Gallagher|258
13|4e57743c-e8ff-562a-90d7-e003cfc075d4|Hilary O Gallagher|258
14|36ce5422-da8b-5e2d-aa0e-2aae4584f17a|James P Gallagher|259
15|7bc71568-3125-5b15-a01c-5e559ddabf7c|John F Gallagher|259
16|905550a7-c14a-5f4a-92b5-178133006bee|Katherine L Gallagher|259
17|eb8d09fe-458d-5594-bbe9-7b98b1b4ec4a|Peter E Gallagher|259
18|815e5f5d-32b0-5c8b-bd67-f4997d495b85|Peter Gallagher|259
19|8ca6ce68-fdda-53c7-9c38-3334d6c80a04|Richard Gallagher|259
20|ef62c6d0-152f-5607-a181-400943ec74b9|Vincent P Gallagher|259
21|3fa4d34d-6fb4-58e6-9647-0aa4a24a4e99|Edward Gallagin|259
22|c6780054-2d7c-5887-b338-df4cecc1ed3e|Verlin I Gallaher|259
23|b626d815-4db3-5d02-8845-6994b407b6a0|Robert H Gallaher Jr.|259
24|35d85ba2-7ce4-52f4-9246-c5daf11b4323|Joseph F Gallant|259
25|13f503e0-cd09-5963-abef-83be13562336|Roy J Gallant|259
26|f236e3b7-2339-58ce-bd9c-bc090f5dff52|L N Gallary|259
27|f6ab9e67-a5e8-5886-adc5-0a9c41ad8439|James P Gallatin|259
29|0de3d5f4-df89-587c-9bb4-14421680520f|Joe E Gallech|259
30|7e96d2f8-148f-5235-9804-2049a7b291a2|Joe E Galleck Jr.|259
31|1ce222da-0bf2-5524-a48e-95bc5fcdab30|Louis C Galleges|259
32|67528e19-5d04-56f2-93ce-c385b5642652|Robert C Gallegly|259
33|61ed9106-475c-511e-be64-c6898a95e1b4|Francisco G Gallegos|259
34|3d6f9af1-d9d4-5cbf-a633-4f1aef6b47c1|Elmer Gallevich|259
35|3c9ca188-1e4b-54c1-a68b-50e77088bf84|Claude A Galley|259
36|4afd23ae-1362-5597-8f9e-fbcc246f9f15|Anacleto Galli|259
37|a4f7ac28-a9a0-5ad1-af51-cc19db1e06a8|William Gallick|259
38|9ba1a015-c88d-5cf7-bc6d-b106adf37013|Edward B Galligan|259
39|f52b89fa-2f6f-5bff-ba2f-3c6f54b97180|James T Galligan Jr.|259
40|12735154-487a-514b-84f4-506eb6538e7f|Donald W Gallimore|259
41|a2c12b00-5af1-5091-b276-523084f0256f|Chester V Gallinari|259
42|94e392eb-0890-5562-9dfc-a9fa153dd660|Anthony J Gallo|259
43|f62edb60-29a1-5221-8df5-edb1e774324e|Armand J Gallo|259
44|27a09ed7-f2a8-584e-b2f4-2608c6ad4ebe|Joseph Gallo|260
45|d2139c40-2519-5490-a78e-7a730b4c35c6|Jean A Gallop|260
46|670e7e90-30d0-5898-aa3a-939a297344ed|Jordan C Gallos|260"""
ROWS = {int(n): (pid, name, box) for n, pid, name, box in
        (line.split("|") for line in COHORT.splitlines())}
# Search aliases do not change transcription or resolve an identity.
DISCOVERY_VARIANTS = {
    3: "Istvan Galfi",
    10: "Fay K. Gallagher",
    13: "Hilary O. Gallagher",
    21: "Edward Beatty Galligan",
    22: "Verlin I. Gallaher",
    23: "Robert H Gallaher",
    30: "Joe E Gallech",
    31: "Louis C Gallegos",
    34: "Elmer Gallevic",
    38: "Edward Beatty Galligan",
    39: "James T Galligan",
    41: "Chester V. Gallinari",
    45: "Jean A. Gallop",
    46: "Jordan C. Gallos",
}
ARMY = {
    5: ("1942-06-17", "226", "cook (excluding private households)", 172),
    6: ("1942-08-13", "017", "electrical engineer", 170),
    13: ("1943-01-21", "657", "rubber-goods production worker", 173),
    17: ("1942-09-15", "992", "student", 304),
    19: ("1942-12-13", "992", "student", 304),
    35: ("1943-02-19", "633", "general woodworking occupation", 173),
    43: ("1943-03-03", "992", "student", 304),
    46: ("1942-09-26", "227", "waiter or waitress (excluding private households)", 172),
}
MAYBE = {3, 4, 10, 11, 12, 14, 15, 16, 18, 20, 21, 24, 26, 29, 30, 31, 33, 36, 37, 38, 39, 45}
ARMY_OPEN = {8, 20, 21, 30, 31, 38}
NOTES = {
    2: "Army code 999 does not identify an occupation or establish unemployment.",
    3: "Compare the original Stefan spelling with Stephen and Istvan as search variants only; no corroboration establishes a different spelling or nationality.",
    4: "Initial A and the original terminal o spelling need confirmation before attaching similar Galiano or Galliano leads.",
    5: "The Army category is cook outside private households; it does not identify a kitchen or workplace.",
    6: "Rows 6 and 7 are already linked to one entity. The Army record supplies electrical engineering, not a firm, laboratory, or professional credential.",
    8: "The Army name materially disagrees with both the given and family names on the indexed row. No evidence of an occupational category was transferred.",
    9: "The indexed major grade is useful for comparison, but it does not establish where he served before OSS.",
    10: "Fay K Gallagher also appears in Box 258. Identical spelling does not establish that these are the same person or that their earlier work was shared.",
    11: "Fay K Gallagher also appears in Box 259. Identical spelling does not establish that these are the same person or that their earlier work was shared.",
    12: "Same-name military leads lack the second independent identifier required for this common-name case.",
    13: "The official group covers rubber-goods production. It does not identify a particular plant, employer, petroleum company, or product.",
    14: "Review the P initial with an original folder before assigning service or civilian evidence for the same name.",
    15: "Several same-name leads are not distinguished by the F initial alone; none was assigned.",
    16: "No independent corroboration connects a dated employer or institutional record to the indexed L initial.",
    17: "The student category gives no school or class year. Do not transfer it to the adjacent Peter Gallagher with no initial.",
    18: "The printed name lacks the middle initial of the adjacent Peter E. entry. Do not transfer Army or student evidence from that row.",
    19: "Private identifier and exact name match; the student category names no institution.",
    20: "The Army record lacks the indexed P initial. Shared surname and given name alone do not establish a person or civilian occupation.",
    21: "The protected field also points to the separate Edward B Galligan row. The spelling on the Army record differs from this row; no role was assigned.",
    22: "The indexed sergeant grade helps distinguish the person, but no preceding unit or civilian employer is documented by that grade.",
    23: "The institutional finding aid search did not verify a Robert H Gallaher Jr. record with the indexed rank and dated earlier role.",
    24: "Retain the F initial and do not assign the occupations of other Gallants based only on a name match.",
    25: "An indexed sergeant grade is not evidence of an earlier branch, unit or civilian workplace.",
    26: "The index gives only initials. Preserve both and seek the full name rather than selecting a similar candidate.",
    27: "The available leads do not independently tie a dated earlier job to the indexed P initial and Box 259.",
    29: "The nearby Joe E Galleck Jr. filing is not linked on the evidence reviewed. Do not transfer an Army lead from that profile.",
    30: "The Army entry uses Gallech and has no junior suffix. The separate Gallech filing and the variant remain unresolved; no occupation was copied.",
    31: "The Army record reads Gallegos with the same initials, but the original ends Galleges. A second corroborating source is needed.",
    32: "The exact C initial and a dated wartime document should anchor any later search; no predating employer was corroborated.",
    33: "Do not assign another Francisco Gallegos record or the Louis C. Gallegos Army candidate to this profile.",
    34: "Gallevic was tried as a search variant only. Neither a nationality nor an earlier assignment follows from the spelling or rank.",
    35: "The wartime code is the broad general woodworking group, not a trade specialty, mill or employer.",
    36: "Similar-name Italian records lack a wartime identity bridge. The index alone does not establish nationality, earlier employment or a posting.",
    37: "The name supplies no middle initial. A match in a directory needs independent OSS or military linkage.",
    38: "The Army name expands this initial but the protected field is shared with the separate Gallagin filing. No role was assigned to either profile.",
    39: "Retain both the T initial and the junior suffix for disambiguation. No dated previous workplace was substantiated.",
    40: "The W initial and wartime archive are needed to distinguish civilian leads. No dated earlier employer was substantiated.",
    41: "The V initial remains integral to identification. A same-surname military result is not sufficient evidence.",
    42: "Army code 999 does not establish work status or a civilian employer.",
    43: "The official student category does not identify the school. The result is not attached to other Gallo profiles.",
    44: "The official board reports waiting tables and Army entry before OSS recruitment; no restaurant, previous unit or exact recruitment date is named. The Army's broader kitchen-work category is not treated as a separate job.",
    45: "Neither the A initial nor the original spelling supports tying this profile to a named employer in a dated record.",
    46: "The Army entry supports a food-service occupation group, not an identified restaurant. The indexed spelling Gallos is not Gallo.",
}

DECISION_ROWS = [
    (2, "f5d7ed37-d9f6-5653-ad62-6db10f6b23c2"),
    (5, "cb3b162f-e2fa-5709-8c7b-dd405e1a5bac"),
    (6, "52ee6095-e66d-5a92-ac14-bd82a91d855b"),
    (7, "0fc010c1-d11c-5079-b125-e9ddd893d96d"),
    (8, "03cf3048-682b-5b2a-b0ea-1f726b2e288b"),
    (13, "492b6872-3340-580f-9f72-399720662319"),
    (17, "0140a572-2064-5b5c-96c6-6481ad97ea64"),
    (19, "c6755be7-eb4a-55b0-ac6c-4c0dd97b3c00"),
    (20, "456c5639-80a6-53ef-bd7e-ae70eedac8c7"),
    (21, "c17d9890-86fc-51b4-84ea-698262ca41a7"),
    (28, "2f07d26d-d59d-5ac5-96ca-abfa59d4346f"),
    (30, "c824aa54-726e-57b8-9fdf-ea1ff3789d65"),
    (31, "4d23b8ef-d8ae-5188-aad3-5ab612c0fdcb"),
    (35, "706fe158-b7bf-58eb-8179-87d93be3e248"),
    (38, "e4b630aa-cebf-57c6-8e1a-5c55396ab859"),
    (42, "8f13a176-3b0c-5eb3-af51-8325f895ae00"),
    (43, "3f9358c9-fd71-59c4-8cc8-a12e0299fed5"),
    (44, "3e4cb1e6-85c0-5599-b78a-cc7f4ef2dbf8"),
    (46, "23a46cb5-cbba-50e6-bac2-360db763ed09"),
]
PROTECTED_AGREEMENT = "The contemporaneous Board report and Army entry match the indexed name and protected identifier. The Board's October 1941 Army-entry month also agrees with the separately dated Army record."
LINKED_AGREEMENT = "Both printed Galione rows are linked to one person. The same archived Army entry agrees with the name and protected identifier on both rows."
STANDARD_AGREEMENT = "The exact recorded name and nonshared private identifier agree between the printed index and the Army record."


def ref(key, locator=None, context=False):
    return dict(source_key=P + key, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    records = [dict(base, key=P + key, locator=loc, access_date="2026-11-29")
               for base, key, loc in zip(official_sources(), ("index", "army", "tech", "codes"), (
                   "PDF p. 160, printed rows and checked names; identifiers withheld",
                   "ASNEF.FIN.DAT; reviewed Army-entry observations only",
                   "PDF pp. 44–46, name, date and civilian category fields",
                   "PDF pp. 170, 172–173 and 304; checked complete three-digit categories",
               ), strict=True)]
    records[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 257–260",
                      rights_notes="Protected identifiers withheld.")
    board = source(P + "board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full",
                   "OSS Personnel Board minutes, Mediterranean theater, April-May 1944",
                   "Office of Strategic Services Personnel Board",
                   "Hoover Institution Library & Archives Digital Collections", "1944-05",
                   "Physical PDF p. 28, item CXXVII, Joseph Gallo; protected identifier withheld", A)
    return records + [dict(board, access_date="2026-11-29")]


def index_refs(row, box):
    printed = "rows 6 and 7" if row == 6 else f"row {row}"
    return [ref("index", f"PDF p. 160, {printed}, Box {box}; identifier withheld", True)]


def claim(aff, text, para, match, timing, refs):
    return dict(key=aff["key"], person_id=aff["person_id"], affiliation_key=aff["key"],
                claim_type="occupation" if aff["occupation"] else "other_pre_oss_affiliation",
                claim_text=text, evidence_paraphrase=para, identity_match_assessment=match,
                temporal_assessment=timing, source_quality=aff["source_quality"],
                claim_confidence=aff["claim_confidence"], publication_status=aff["publication_status"],
                match_notes=match, sources=refs)


def army_observation(row, pid, refs, match):
    when, code, label, page = ARMY[row]
    student = code == "992"
    timing = "This is the date of the recorded Army-entry observation, not the actual tenure or established date of transition to OSS."
    aff = dict(key=f"{P}{row}-army", person_id=pid, role_title=label, occupation=None if student else label,
               relationship_type="student" if student else "unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    return aff, claim(aff, f"The Army entry dated {when} records the civilian category {label}. It names no {'school' if student else 'employer'}.",
                      f"The complete civilian category code {code} matches this occupational group.",
                      match, timing, refs + [ref("army", f"Dated entry {when}; identifier withheld"),
                                             ref("tech", context=True),
                                             ref("codes", f"Code No. 30, physical p. {page}, code {code}")])


def gallo_observations(pid, refs):
    common = dict(person_id=pid, identity_confidence="confirmed", claim_confidence="confirmed",
                  source_quality=A, publication_status="published")
    civilian_timing = "The Board records waiting tables in civilian life before the Army and OSS. It names no employer and does not date the end of the civilian role."
    occupation = dict(common, key=P + "gallo-waiter", role_title="waiter", occupation="waiter",
                      relationship_type="unknown", date_precision="Civilian role before October 1941; tenure unknown",
                      pre_oss_temporal_basis="documented_prewar", research_notes=civilian_timing)
    army_timing = "The Board gives the Army-entry month and later OSS recruitment. The Army record gives the entry day. No transfer date or previous unit is established."
    army = dict(common, key=P + "gallo-army", organization_key="army", organization_name_as_found="Army",
                role_title="U.S. Army service before OSS recruitment", occupation=None, relationship_type="military_assignment",
                start_date="1941-10-07", date_precision="Army entry only; recruitment date unknown",
                pre_oss_temporal_basis="probable_immediate", country="United States", research_notes=army_timing)
    dated = refs + [ref("board"), ref("army", "October 7, 1941 Army-entry date; identifier withheld")]
    return [(occupation, claim(occupation, "The OSS Personnel Board reports that Joseph Gallo worked as a waiter in civilian life.",
                               "The Board gives the civilian occupation without a named workplace.",
                               PROTECTED_AGREEMENT, civilian_timing, refs + [ref("board")])),
            (army, claim(army, "Joseph Gallo entered the U.S. Army in October 1941 and was subsequently recruited for OSS.",
                         "The Board reports Army entry before OSS recruitment; the Army entry corroborates the date.",
                         PROTECTED_AGREEMENT, army_timing, dated))]


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (pid, name, box) in ROWS.items():
        note, reject, match, count = NOTES[row], None, None, 1
        identity = "ambiguous" if row in MAYBE else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        category = {}
        refs = index_refs(row, box)
        if row in ARMY or row in {2, 42}:
            identity, count = "high_confidence", 2
            match = LINKED_AGREEMENT if row == 6 else STANDARD_AGREEMENT
        if row in ARMY:
            aff, fact = army_observation(row, pid, refs, match)
            affiliations.append(aff)
            claims.append(fact)
            count = 4
            if ARMY[row][1] != "992":
                status = "occupation_only_found"
        if row in ARMY_OPEN:
            reject = match = note
            count = 2
        if row == 8:
            identity, status = "conflicting", "conflicting_sources"
        if row in {10, 11, 12, 18, 23, 29, 33, 36, 39}:
            reject = note
        if row == 44:
            identity, status, match, count = "confirmed", "occupation_only_found", PROTECTED_AGREEMENT, 5
            category = dict(personnel_category="enlisted_army_personnel", commissioned_officer=False)
            for aff, fact in gallo_observations(pid, refs):
                affiliations.append(aff)
                claims.append(fact)
        action = f"Examine Box {box} for a dated personnel statement, earlier organization, or identifiers that distinguish this profile. {note}"
        if row == 44:
            action = "Check Box 260 for the employer or workplace, prior Army unit, and recruitment date. Retain the Board account without naming a restaurant or redesignating Army service as civilian employment."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match,
                            research_status=status, manual_review_required=identity not in {"confirmed", "high_confidence"},
                            archival_review_priority="critical" if row in MAYBE or row == 8 else "high",
                            next_action=action, **category))
        official = DISCOVERY_VARIANTS.get(row, name)
        row_locator = "rows 6 and 7" if row == 6 else f"row {row}"
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'Index p. 160 {row_locator} (Box {box}); "{name}" with OSS, wartime, occupation, employment and biography; '
                                         f'"{official}" with archives.gov, CIA Reading Room, loc.gov and GovInfo domains.'),
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T01:10:30-05:00", completed_at="2026-11-29T01:17:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(reject is not None),
                             rejection_reasons=reject, research_notes=note + " Search listings are not final sources.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1070-page160-v1"))
    organization = dict(key="army", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4",
                        canonical_name="United States Army", historical_name="U.S. Army",
                        aliases=["Army", "Army Airborne"], organization_type="military service",
                        sector="military", country="United States",
                        normalization_notes="Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations.")
    return dict(bundle_version="batch-1070-page160-v1", reviewer="Before OSS page 160 records review",
                sources=sources(), organizations=[organization], affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


def write_decisions():
    special = {7: NOTES[6], 8: NOTES[8], 28: "Exact recorded name and Army date corroborated by separate OSS board minutes. Other filing remains unresolved."}
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, candidate in DECISION_ROWS:
            outcome = "conflicting" if row == 8 else "plausible" if row in ARMY_OPEN else "accepted"
            writer.writerow(("candidate_match", candidate, outcome,
                             f"Page 160 row {row}. " + special.get(row, NOTES.get(row, "")),
                             "Before OSS page 160 reviewer", "army-page160-v1"))


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_decisions()
