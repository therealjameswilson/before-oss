"""Deterministic, reviewed page 317 evidence; no private identifiers."""
from __future__ import annotations

import json
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "research/evidence-page317-mergenovich-messenger-review_batch-1062_2026-11-28.json"
VERSION = "before-oss-b1062-v1"

# Each line is PDF row, person ID, indexed display, box, previous max attempt.
COHORT = """1|aef7d0f9-5cb0-5db5-9304-7c7654a4959e|Peter Mergenovich|518|5
2|2bbc80f5-2fce-583a-9a99-09c81c24a4df|Frederick W Mergenthaler|518|5
3|0497d974-9ee7-5759-aaba-daf665cd4420|John H Mergenthaler|518|5
4|b30d631d-bd15-5b19-89d6-19bc67fadd87|Alfred T Merian|518|5
5|e17a5828-bc9e-545b-a356-8dc73b73e5a5|Benjamin D Meritt|518|5
6|7b5cf14b-f5b5-58b4-bab2-a6ff99802643|William L Meritts|518|5
7|b6446d7a-dea9-5b1f-bc95-255d6d0f0108|Kurt Merlander|518|5
8|a9ef0c5b-33b3-5b85-b86b-835d499669e7|Carl F Merlet|518|5
9|872e87cb-f1b0-5a31-9ca1-d3923e676ce4|Eliser Merlin|518|5
10|489bc747-d925-5cbb-ae10-72905e2c4895|Louis M Merly|518|5
11|d762b661-3182-5f04-8ef3-8ae8a21db10d|Rene J Mermet|518|5
12|59b8e455-1c85-5ea4-a087-e756d4d1f5b3|Peter G Mero|518|6
13|7f5aefbf-6e66-53b0-9ec5-c6f54878ed73|Clement E Merowit|518|5
14|d739762b-0c18-50a0-9839-0a81f5b85e13|David J Merrell|518|5
15|d29ac6ed-bb95-52f4-b7cb-fdc8a64fd9d8|Glen M Merrell|518|5
16|98e21836-16bc-5bef-b94d-a5aff1d19521|A W Merriam|519|6
17|4f2609bd-31e6-5cd8-bdd3-87b250a54ec4|A W Merriam|519|5
18|18b28233-0862-55ef-aec7-eef3a378c0b7|Florence T Merriam|519|5
19|cea6c22b-a0dc-53e9-a302-66fdc0ab499f|Gordon Merrick|519|5
20|dbe10c0a-3d2d-5393-bf15-ffd6bdc52570|Ray D Merrick|519|4
21|4893f03a-4081-5c87-92f2-fcf0b68f605a|Morehouse N Merrifield|519|4
22|23c1c795-e55c-5611-8841-f3e5639b1699|Allen H Merrill|519|4
23|68d6f100-bf29-580d-b07e-3b91df95aec7|Avis J Merrill|519|4
24|2543b2e9-1634-57b5-9ef8-2f0ef452ba62|Edwin K Merrill|519|4
25|9874ad1f-15c6-5897-9b0e-aa2f1e75d32a|Hiram Merriman|519|4
26|fb95af3d-0f66-50ed-b2be-e134b6fbcd49|John Merrin|519|4
27|71423825-bc76-55b7-b936-8c3404040b90|F Nevill Merritt|519|4
28|388e7b6c-1236-50c8-8d69-eaddb51ec368|Lawrencee N Merritt|519|4
29|a41c5a2d-28b2-581e-99a6-080dc97e8678|Malcolm Merritt|519|4
30|e9a37a58-d576-543c-90c0-77421678dadb|William L Merritts|519|4
31|a39413e5-52b5-5b95-9404-cdc0f204df7b|Leonard H Merriwether|519|4
32|4fec1688-2e7e-55c9-bb40-6b7f0628889e|Earl A Merryman|519|4
33|ff55fb90-c2af-5dfc-984d-c93621164832|Charles P Mersereau|519|4
34|b5cda37e-3676-5352-b8cc-2771aab69c83|Harriet J Merwin|519|4
35|e5aa9b62-fdba-58e9-b26f-fa718d34366b|Janette M Merwin|519|4
36|4779e499-1572-597f-97d0-f13e21aa77c9|Saul Meschenberg|519|4
37|88f5835c-4b50-5611-af91-a4bf63e2201c|Charles P Meserau|519|4
38|87040ff0-ff0b-58dd-9c7e-b78d2bd5198f|John J Meshna|519|4
39|3cf46178-ebea-5749-bb3a-ea21d5bcdcd9|George F Meslans|519|4
40|2a2d9879-fa60-5902-8c2c-2edc8c6ab186|Frank C Mesle|519|4
41|ea1428ba-a3bd-5261-8727-73e24be1aee4|Jerome Meslin|519|4
42|482ff7b7-4706-5f52-bd7e-908b790b1dcb|Walter L Mess|519|4
43|7d6cf793-7ff2-5164-9142-63aa20f62bb1|Carl Messelt|519|3
44|c6253bba-891e-5185-a83b-fd472b684557|Peter C Messemer|519|4
45|58e3360e-1a64-5aa2-998f-9ff9493320fb|Leon C Messenger|519|3
46|ee3fcebc-aa82-529e-94e3-81186cb61751|Leon C Messenger|520|2"""
ROWS = {int(r): (person, name, box, int(prev)) for r, person, name, box, prev in
        (line.split("|") for line in COHORT.splitlines())}

# PDF physical page locators for each verified code, including the 1942 amendment.
ARMY = {
    11: ("1942-11-07", "591", "manufacturing foreman", 175),
    20: ("1942-09-03", "736", "chauffeur or bus, taxi, truck, or tractor driver", 174),
    21: ("1942-08-29", "031", "secondary-school teacher or principal", 171),
    26: ("1942-12-10", "992", "student", 304),
    29: ("1943-05-20", "105", "general office clerk", 171),
    36: ("1943-06-16", "117", "file clerk", 171),
    38: ("1941-03-06", "110", "printing or publishing clerk, not elsewhere classified", 171),
    41: ("1942-09-02", "097", "manager or official, not elsewhere classified", 171),
    44: ("1943-03-26", "136", "statistical clerk or compiler", 171),
}
PRESERVE = {
    5: "verified_employer_found", 6: "conflicting_sources", 12: "occupation_only_found",
    14: "conflicting_sources", 19: "verified_employer_found", 28: "conflicting_sources",
    30: "conflicting_sources", 33: "conflicting_sources", 37: "conflicting_sources",
    40: "documented_prewar_employer_found", 42: "documented_prewar_employer_found",
    43: "requires_archival_review", 45: "requires_archival_review", 46: "requires_archival_review",
}
IDENTITY_REVIEW = {7, 13, 16, 17, 32}

DISCOVERY = {
    7: ("NYPL lists a 1941 Kurt Merlander file among non-grantees of the Emergency Committee in Aid of Displaced Foreign Scholars. The finding aid proves neither employment nor a grant nor that the file subject is the Box 518 person.", ("nypl",)),
    13: ("The 1940 Citizens’ Housing Council study credits Clement E. Merowit as subcommittee chair. The Library of Congress also indexes a newspaper biographical file. Neither source connects that person to the indexed captain or indicates paid employment by the Council.", ("housing", "loc")),
    32: ("The September 1946 Broadcasting staff note names Earl Allison Merryman as an FCC monitoring officer in 1940–1942 and describes Navy service after that. The unranked Box 519 row does not establish that this is the same Earl A. Merryman.", ("radio",)),
}
IDENTITY_ACTION = {
    7: "Compare Box 518 with NYPL MSS 922, box 95, folder 12. Check for a shared identity or assignment before attaching the 1941 lead.",
    13: "Compare the Box 518 captain file with the Cornell and New York housing records. The Library of Congress newspaper biographical file is a second pull lead.",
    16: "Request the Box 519 lieutenant colonel file by rank and indexed identifier; do not substitute the lieutenant file.",
    17: "Request the Box 519 lieutenant file by rank and indexed identifier; do not substitute the lieutenant colonel file.",
    32: "Check Box 519 for a full middle name, FCC service, or Navy radio duty before assigning the trade-journal chronology.",
}

SPECIFIC = {
    1: "An exact-name Navy burial lead lacks an OSS assignment or Box 518 link; the index gives no rank to compare.",
    3: "A fresh scan of the official Army file returned no matching record for the indexed identifier.",
    8: "The NACA report lead names Charles F. Merlet rather than Carl F. Merlet and is postwar.",
    9: "The exact indexed name and Eliezer variant produced no corroborating result; the eight-digit index identifier produced no record in the reviewed Army file.",
    10: "Earlier Library of Congress newspaper results were rejected as OCR false matches.",
    12: "The NPS history identifies an earlier Chicago investment executive but names no employer. Postwar patent and company references cannot fill that gap.",
    15: "The official Army file returned no match for this indexed identifier; other Merrell names do not corroborate it.",
    16: "The lieutenant colonel and lieutenant rows carry different indexed identifiers. The initial-only name cannot select a biographical candidate.",
    17: "The lieutenant and lieutenant colonel rows carry different indexed identifiers. The initial-only name cannot select a biographical candidate.",
    22: "The earlier newspaper hit could not identify the Box 519 person.",
    24: "The index prints the clipped note ‘docume’. Earlier newspaper hits did not establish identity or employment.",
    25: "The educator namesake was not linked to Box 519.",
    27: "The index puts F in the given-name cell and Nevill in the adjacent cell. The reverse-order search variant is not a correction.",
    31: "Both Merriwether and Meriwether were considered in the prior search; neither supplies an identity bridge.",
    35: "The prior study tested Janette and Jeanette without establishing a predecessor.",
    38: "The postwar electronics dealer evidence does not establish that business as the Army-entry employer.",
    43: "The Carl I. Messelt lead lacks a link to the unranked Box 519 row.",
    45: "The earlier directory hit concerns Lawrence C. Messenger. The different boxes and uneven detail of the two Leon C. Messenger rows prevent assigning one biography.",
    46: "The earlier directory hit concerns Lawrence C. Messenger. This unranked row remains separate from the neighboring Box 519 corporal.",
}


def sources():
    # Prior metadata identify the same frozen publications. Give this page
    # its own evidence locators and distinct keys; don't edit earlier citations.
    official = []
    for record, key, locator in zip(
        prior_official_sources(),
        ("index", "army", "tech", "codes"),
        (
            "PDF page 317, rows 1–46; all printed rows visually reviewed",
            "ASNEF.FIN.DAT; page 317 private identity comparisons rerun against the complete file",
            "PDF physical pages 44–46; Army-entry date and civilian-occupation field definitions",
            "PDF physical pages 171, 174, 175 and 304; 1942 Code No. 30 amendment at physical page 304 (printed p. 284)",
        ), strict=True,
    ):
        source = {**record, "key": f"b1062-{key}", "locator": locator}
        if key == "index":
            source["archival_identifier"] = "RG 226, Entry A1-224, Boxes 518–520"
            source["rights_notes"] = "Printed rows, name forms and box assignments remain separate; private identifiers withheld."
        if key == "codes":
            source["rights_notes"] = "Coded occupations and student status are distinct from named employment."
        official.append(source)
    leads = [
        ("nypl", "https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf",
         "Guide to the Emergency Committee in Aid of Displaced Foreign Scholars records",
         "New York Public Library", "1941 (folder date)", "Series I.B, non-grantees, box 95, folder 12"),
        ("housing", "https://chpcny.org/wp-content/uploads/2013/03/CHPC-Why-Do-Tenants-Move-A-Study-of-the-Moving-Habits-and-Attitudes-of-1219-New-York-Families.pdf",
         "Why Do Tenants Move? A Study of the Moving Habits and Attitudes of 1219 New York Families",
         "Citizens’ Housing Council of New York", "1940-10", "Title page and subcommittee roster"),
        ("loc", "https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf",
         "New York World-Telegram and the Sun Newspaper Photograph Collection: Biographical File, M to Z",
         "Library of Congress, Prints and Photographs Division", None, "Biographical File M; Merowit, Clement E."),
        ("radio", "https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1946/1946-09-30-BC.pdf",
         "Broadcasting: Technical staff notices", "Broadcasting Publications", "1946-09-30",
         "Technical section, Earl Allison Merryman notice"),
    ]
    return official + [
        dict(key=f"b1062-{key}", stable_url=url, title=title, author_creator=publisher,
             repository_publisher=publisher, publication_record_date=date, locator=locator,
             access_date="2026-11-28", source_quality="B_authoritative_institutional" if key in {"nypl", "loc"} else "C_reputable_contemporary_or_scholarly",
             rights_notes="Citation and project paraphrase only. An unresolved identity lead, not a public employment claim.")
        for key, url, title, publisher, date, locator in leads
    ]


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (person, name, box, prior) in ROWS.items():
        review = DISCOVERY.get(row)
        note = SPECIFIC.get(row)
        manual = True
        priority = "high"
        action = f"Review Box {box} for identity details and a dated pre-OSS employer or assignment."
        reviewed = 1  # Original index page
        if row in ARMY:
            date, code, role, page = ARMY[row]
            is_student = role == "student"
            key = f"b1062-army-row{row}"
            status = "requires_archival_review" if is_student else "occupation_only_found"
            manual = False  # identity verified previously; chronology still needs file review
            label = "student status" if is_student else "a civilian occupation category"
            note = f"The exact or compatible name and nonshared identifier in the Army record establish {label} as recorded at entry on {date}, but name no institution or employer."
            action = f"Review Box {box} for a named institution or employer and for the chronology of the OSS assignment."
            affiliations.append(dict(
                key=key, person_id=person, role_title=role,
                **({} if is_student else {"occupation": role}),
                relationship_type="student" if is_student else "unknown", start_date=date,
                end_date=date, date_precision="Army-entry record date only; not the start or end of the civilian activity.",
                pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                claim_confidence="medium", source_quality="A_direct_official",
                publication_status="publish_qualified",
                research_notes="Not a named employer or a demonstrated immediate pre-OSS affiliation.",
            ))
            claims.append(dict(
                key=key, person_id=person, affiliation_key=key,
                claim_type="other_pre_oss_affiliation" if is_student else "occupation",
                claim_text=f"The Army entry record dated {date} gives the category {role}. It names no employer or institution.",
                evidence_paraphrase=f"The official Army record reports civilian entry code {code}; the visually checked official list defines it as {role}.",
                identity_match_assessment="High confidence: private identifier agrees without sharing, and the names agree or have compatible additional initials or suffix.",
                temporal_assessment="The Army record dates the observation, not the beginning or end of the activity, and does not establish its sequence relative to OSS.",
                source_quality="A_direct_official", claim_confidence="medium", publication_status="publish_qualified",
                match_notes="No named organization or immediate predecessor is inferred; identifiers are not public.",
                sources=[
                    {"source_key": "b1062-index", "support_type": "context_only", "locator_override": f"PDF p. 317, row {row}; private identifier withheld"},
                    {"source_key": "b1062-army", "locator_override": f"Matched entry dated {date}; private identifier withheld"},
                    {"source_key": "b1062-tech", "support_type": "context_only"},
                    {"source_key": "b1062-codes", "locator_override": f"PDF physical p. {page}, civilian occupation code {code}"},
                ],
            ))
            reviewed = 4
        elif row in IDENTITY_REVIEW:
            status, priority = "needs_identity_review", "critical"
            action = IDENTITY_ACTION[row]
            if review:
                note, refs = review
                reviewed += len(refs)
                claims.append(dict(
                    key=f"b1062-withheld-lead-row{row}", person_id=person, claim_type="identity",
                    claim_text="A same-name archival or trade-publication lead requires an independent link to the indexed person.",
                    evidence_paraphrase=note,
                    identity_match_assessment="Unresolved; there is no independent connection between the document subject and this index row.",
                    temporal_assessment="The source supplies chronology for its own subject, not for the indexed person.",
                    source_quality="B_authoritative_institutional" if row == 7 else "C_reputable_contemporary_or_scholarly",
                    claim_confidence="low", publication_status="withheld_low_confidence",
                    match_notes="Keep the lead for file comparison; do not attach its employer, role or biography to the public profile.",
                    sources=[{"source_key": f"b1062-{ref}"} for ref in refs],
                ))
        elif row in PRESERVE:
            status = PRESERVE[row]
        else:
            status = "requires_archival_review"
        if row not in PRESERVE or row in ARMY:
            updates.append(dict(person_id=person, research_status=status, manual_review_required=manual,
                                archival_review_priority=priority, next_action=action))
        if row in {3, 6, 9, 14, 15, 28, 30, 33, 37, 45}:
            reviewed += 1  # Official Army file, including exact-key misses
        # A checkpoint for review performed now, not a replay of old searches.
        # Earlier search queries and negative results remain in their own attempts.
        attempts.append(dict(
            key=f"b1062-page317-row{row}", person_id=person, source_adapter="manual_index_and_evidence_recheck",
            query_text=f"PDF p. 317 row {row}, Box {box}: {name}; prior saved source review and Army identifier comparison where eligible",
            query_variant_type="visually_verified_page_cohort",
            started_at="2026-11-28T22:33:00-05:00", completed_at="2026-11-28T22:37:00-05:00",
            outcome="source_reviewed", sources_reviewed=reviewed,
            research_notes=note or (
                "Prior documented result or existing conflict retained; no new affiliation was assigned."
                if row in PRESERVE else
                "Reviewed the printed row and earlier saved search outcome. No reliably linked pre-OSS employer was documented in that material."
            ),
            next_action=action, attempt_number=prior + 1, research_agent_version=VERSION,
        ))
    return dict(bundle_version="batch-1062-v1", reviewer="Before OSS page 317 evidence review",
                sources=sources(), organizations=[], affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


def main():
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    print(json.dumps({"output": str(OUTPUT), "affiliations": len(bundle["affiliations"]),
                      "person_updates": len(bundle["person_updates"]), "attempts": len(bundle["research_attempts"])}))
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
