"""Audited first reviews for the 44 remaining people on index page 163."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page163-garvin-gautier-review_batch-1073_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1073.csv"
P = "b1073p163-"
COHORT = """1|bf4e9b3f-51a5-51fa-8a1b-8301195ca1fa|Daniel T Garvin|263
2|1b224f98-8e9b-53c0-bc98-2ef31737e0c2|Edward J Garvin|263
3|a00b6c55-f7fb-5fbf-8ab6-a3973e9c3f2d|David A Garwood|263
4|0b798a42-3e70-5688-a290-87a2bc97def4|Natalie Garwood|263
5|eace424d-a9d1-53c2-ba18-d81c2393eff3|Sterling R Garwood|263
6|35c2550c-a316-5771-a943-98eb37c21803|Hugh S Gary|263
7|898f7585-9e93-5f43-932e-fb711dcb5c2f|William L Gary|263
8|77cdff2c-b066-5c90-8b96-262570489a1b|Joe Garza|263
9|2540b68c-351b-5d23-a86f-3e99c5efbdf4|Matilde Z Garza|263
10|e2480704-3723-5010-8682-0726d8f1d3b1|Frank Gascio|263
11|50abe75d-4e59-5008-b682-d5aff6c1ca8c|Edward P Gaskell|263
12|e7b47005-5f4b-5e70-a572-b3136e9f609d|Earnest R Gaskill|263
13|596a1c15-e58e-5d77-93d3-5aa1d4de2b5f|Herbert Gaskin|263
14|ae234d26-5b0a-5c92-a265-e60a3b2c397d|Eldon M Gaskins|264
15|18c6c5b8-2551-5cd9-84c2-48f6e5252202|Tony F Gasparich|264
16|6c33b87f-e9fb-58d9-829d-859c7c89ea60|William Gasperow|264
17|f34bf1f0-bbfe-5b62-aa5b-8475a8d71531|Louis Gaspredes|264
18|1f7312a5-b455-5c66-ad63-817817d73a50|Mary E Gasque|264
19|23c6ef08-e501-5665-8f8a-96a919e4afe1|David L Gass|264
20|db864d83-b75e-5a2d-b569-1cd37957120c|Mildred Gasser|264
21|df85b585-796e-5a0c-986e-14a52e9d02a3|John Gaston|264
22|3be097ea-e5d3-5288-99b9-4495f35d3592|Vestal C Gaston|264
23|f306a9de-f10e-5756-a592-b1e06ddc7417|Paul L Gaston Jr.|264
24|10cde1dc-feac-5af8-8a53-3dac7d0d9577|Roland F Gastongway|264
25|5a5951bb-1d93-5480-b6cb-8252b61ceda2|J G Gately|264
26|10b9ac16-9564-5c8a-8f12-fe75900da796|Mary J Gates|264
27|db71aa50-82b0-51eb-9076-4dab2592d4c4|Walter E Gates|264
28|8ae8731d-7768-59cf-bcc9-9a7d878e8e9d|Ralph B Gatewood|264
29|bbceda56-b6d8-5722-bfd2-d03386bec4b0|Joseph Gati|264
30|bdf3a324-774b-572a-b8cd-40451c1e0b56|Edith G Gatlin|264
31|6ecec180-16bb-5733-ab9d-4f24a1c05b32|Anthony Gatto|264
32|f6f57644-2ff4-5689-b9ae-e58e0f4100d7|Carmine Gattuso|264
33|a6200b94-330e-509a-92b4-85e50746183a|Josepsh A Gaudet|264
34|858573cc-ab33-5438-95c6-aeec7e50edfe|Romeo E Gaudet|264
35|5296755e-c0f5-51a3-92dc-a8f5c8ac7f1e|Olga T Gaudioso|264
36|843df724-3679-5909-bdcd-f89018b730ac|William G Gaughan|264
38|7c7dc8ec-ce3c-5d0c-9640-ab4623bd89ca|Charles Gauld|265
39|1d7b8039-72d8-550d-8550-93a670ad3e1d|Charles R Gault|265
40|f9965fff-7ee8-55a9-b6b6-9bf5cba2d017|Leonard P Gault|265
41|93d579c6-4986-5eaa-baca-ed03802413a1|Edward Gauly|265
42|0620b1bb-6425-5e1d-9690-4624e76c30fe|A Gaumon|265
43|f8693ff9-2c85-54cf-a218-59503c84a166|Christian D Gauss|265
44|5880f7bf-5e6a-55f6-b6e9-e2c223720cff|Jeanne M Gauthier|265
45|0ee72fcc-10cd-5b8b-aeb0-5e8d23008027|Bernard F Gautier|265"""
ROWS = {int(n): (pid, name, box) for n, pid, name, box in
        (line.split("|") for line in COHORT.splitlines())}
VARIANTS = {
    3: "David A. Garwood",
    5: "Sterling R. Garwood",
    6: "Hugh S. Garry",
    9: "Matilde Z. Garza",
    11: "Edward P. Gaskell",
    12: "Ernest R Gaskill",
    17: "Louis Gaspredes",
    19: "David L. Gass",
    22: "Vestle C Gaston",
    23: "Paul L. Gaston Jr",
    24: "Roland F. Gastongway",
    25: "J. G. Gately",
    27: "Walter E. Gates",
    29: "Joseph Gáti",
    32: "Carmine C Gattuso",
    33: "Joseph A Gaudet",
    36: "William G. Gaughan",
    42: "A. Gaumon",
    43: "Christian D. Gauss",
    44: "Jeanne M. Gauthier",
    45: "Bernard F. Gautier",
}
ARMY = {
    14: ("1943-01-26", "387", "fishing or oystering occupation", 172),
    16: ("1943-02-18", "001", "accountant or auditor", 170),
    19: ("1943-06-14", "097", "managerial or official occupation (not elsewhere classified)", 171),
    27: ("1942-07-22", "475", "machinist", 173),
    28: ("1942-12-10", "072", "retail manager", 171),
    31: ("1942-10-22", "757", "laundering, cleaning, dyeing, or pressing occupation", 174),
    32: ("1942-08-03", "460", "shoemaking or shoe repair outside factories", 173),
    39: ("1943-05-20", "819", "textile-manufacturing occupation (not elsewhere classified)", 173),
    45: ("1942-07-11", "732", "construction occupation (not elsewhere classified)", 174),
}
ARMY_DECISIONS = [
    (6, "69043664-c612-5d2f-9732-fdad286ce7b4"),
    (14, "2861177a-2343-5cdc-a559-6c77edcaccef"),
    (16, "d1149777-f1ee-544b-97f7-e2eb25a479af"),
    (19, "a357725d-9dda-5313-a3a9-c23ba4f20b30"),
    (22, "092a4d81-9599-50a0-ab1d-bb124669e6c6"),
    (27, "e0cbb9d6-10c2-531d-9d55-7b0cb9085bed"),
    (28, "e1e9658b-a2b9-5bbf-ba6d-96ddc0747589"),
    (31, "5a3f9887-b91f-5901-b83a-9049c0cc7d74"),
    (32, "4856e4dd-5bf7-5b89-b28e-5f1792cc8cd6"),
    (33, "a9c4507e-65a0-5caf-8207-ffe38898bc99"),
    (39, "5f571ad4-59f4-5db8-b950-b61363676144"),
    (45, "6e6ba601-ead3-5e40-b62f-6390ad916ebe"),
]
PLAUSIBLE_ARMY = {6, 22, 33}
IDENTITY_REVIEW = {3, 4, 8, 9, 11, 12, 13, 18, 20, 21, 22, 23, 25, 26, 30, 33, 34,
                   35, 36, 38, 40, 42, 43, 44}
NOTES = {
    1: "No independently linked earlier workplace was found. Preserve the T initial and keep the nearby Edward J. Garvin entry separate.",
    2: "The wartime namesake leads did not corroborate the J initial and the Box 263 filing together. No earlier workplace was assigned.",
    3: "The A initial is needed to distinguish this record from other Garwood filings. A date and another identity clue are still needed.",
    4: "Modern same-name results do not match the wartime chronology. No period employer was substantiated.",
    5: "The indexed R initial and distinctive given name are retained; no independently dated earlier organization was confirmed.",
    6: "The OSS roster's Hugh S. Garry is a plausible variant. A protected Army identifier is shared with the separate Gary/Hugo index row on page 220; no job or confirmed identity is transferred.",
    7: "Retain the L initial. The Gary/Garry shared-identifier case involves different indexed names and did not establish a role for this profile.",
    8: "A common name without an initial requires more identifiers. The official-domain results do not connect earlier work to this filing.",
    9: "Preserve Matilde and the Z initial. No period institutional affiliation was substantiated, and no gender or nationality is inferred from the name.",
    10: "Searches for the printed name did not verify an earlier workplace or posting. Compare period civil and military records with the original folder.",
    11: "The lieutenant-colonel grade narrows the case, but does not establish the service branch or an earlier posting; other wartime Gaskells remain separate.",
    12: "The index prints Earnest. Ernest was searched as a variant only; it is not substituted without supporting records.",
    13: "Without a middle initial or an independent wartime document, no same-name earlier role is assigned.",
    14: "The Army code covers fishermen and oystermen, with no stated fishery, vessel, employer, specialty or self-employment finding.",
    15: "Period service leads under similar names do not firmly identify an earlier workplace or preceding assignment.",
    16: "The Army category covers accountants and auditors. It names no firm; a different Gasperow's accounting career is not this person's evidence.",
    17: "Keep the distinctive printed spelling; the public-source check did not identify earlier work with independent corroboration.",
    18: "The E initial and the wartime context must be independently matched before assigning a civil-service or same-surname lead.",
    19: "The Army code covers a broad managerial or official category; it does not identify a business, title, government department or military posting.",
    20: "No wartime identifier tied a dated earlier job to the indexed Mildred Gasser.",
    21: "The name occurs in unrelated historical records. None provided the additional identifiers needed to connect a dated earlier role.",
    22: "The original prints Vestal and has a 'possible' note. The Army form Vestle remains plausible, not verified; no category was transferred.",
    23: "Preserve the L initial and junior suffix. Uncorroborated same-name careers were not used as earlier employment.",
    24: "The F initial and distinctive surname were retained. No documented earlier role was identified.",
    25: "Only the initials J. G. are printed. No expanded given name or earlier workplace is assigned from search matches alone.",
    26: "Retain the J initial. No same-name occupational or institutional lead had independent wartime corroboration.",
    27: "The Army entry identifies the machinist group, but no plant, employer, or assignment is identified by that code.",
    28: "The Army code is retail managers. It establishes neither the store nor ownership or self-employment.",
    29: "A compiled OSS roster repeats the name and technician grade but does not identify earlier work. The earlier directory namesake lacks an independent link.",
    30: "Keep the G initial; no dated workplace was independently connected to this personnel row.",
    31: "The Army entry identifies a broad laundering, cleaning, dyeing, or pressing category. Neither the establishment nor the particular trade is specified.",
    32: "The Army entry at the nonshared identifier includes a C initial missing from the index and names the shoe-repair or shoemaking group outside factories. It does not name a shop or establish ownership.",
    33: "The printed first name is Josepsh and the Army name is Joseph. No other wartime record reviewed reconciles the spelling; the occupation remains unassigned.",
    34: "Retain Romeo E. Gaudet as a separate person. No workplace or military evidence from the separate Josepsh row was transferred.",
    35: "Preserve the T initial. Evidence from a similar surname did not substantiate earlier work.",
    36: "The G initial is an identity clue, not support for a later same-name military, professional, or official career.",
    38: "The original prints Gauld without an initial. Do not combine it with the nearby Charles R. Gault Army match.",
    39: "The Army category identifies a broad group in textile manufacturing. The code does not specify a mill, employer, or textile specialty.",
    40: "The P initial and the spelling Gault distinguish the filing; no earlier role was verified from similar names.",
    41: "Keep Gauly as indexed and distinct from the Gaul and Gault findings. No workplace was corroborated.",
    42: "The original gives only A and the note 'Canadia'. A Canadian lead is worth archival follow-up, but no full name, nationality, unit, or earlier role was substantiated.",
    43: "The D initial matters. Do not attach the life or employer of the better-known Christian Gauss without an independent link.",
    44: "Retain the M initial and the exact Gauthier spelling. Similar French and Allied records did not corroborate a dated earlier role.",
    45: "The Army code covers a broad construction category. The indexed staff-sergeant rank does not identify the civilian workplace or trade.",
}


def ref(slug, locator=None, context=False):
    return dict(source_key=P + slug, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    items = [dict(base, key=P + slug, locator=loc, access_date="2026-11-29")
             for base, slug, loc in zip(official_sources(), ("index", "army", "tech", "codes"), (
               "PDF p. 163, names and ranks checked against the original image",
               "ASNEF.FIN.DAT; bounded private identity comparison and dated Army entries",
               "PDF pp. 44–46; name, date and civilian occupation fields",
               "PDF pp. 170–174; full three-digit occupations",
             ), strict=True)]
    items[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 263–265",
                    rights_notes="Protected identifiers withheld.")
    items.append(dict(source(P + "directory", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full",
                             "OSS Personnel Directory, Mediterranean Theater", "Office of Strategic Services",
                             "Hoover Institution Library & Archives Digital Collections", "1944",
                             "Physical PDF p. 7, entry 206, Hugh S. Garry; a possible source variant", A),
                      access_date="2026-11-29"))
    return items


GARRY_MATCH = ("The wartime roster has the same given name and S initial but spells the surname Garry. "
               "The Army record's protected identifier is shared with a different indexed name. "
               "The two original index entries must remain separate until their folders clarify the linkage.")


def army_observation(row, pid, idx, match):
    when, code, label, page = ARMY[row]
    timing = "This dates the Army-entry observation, not the individual's tenure or transfer. The entry does not name an employer."
    key = f"{P}{row}-army"
    aff = dict(key=key, person_id=pid, role_title=label, occupation=label,
               relationship_type="unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    claim = dict(key=key, person_id=pid, affiliation_key=key, claim_type="occupation",
                 claim_text=f"The Army entry dated {when} records the civilian category {label}.",
                 evidence_paraphrase=f"The full code {code} identifies the cited occupational group, not a named organization or exact job title.",
                 identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                 source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
                 sources=[idx, ref("army", f"Dated entry {when}; protected identifier withheld"),
                          ref("tech", context=True), ref("codes", f"Code No. 30, physical p. {page}, code {code}")])
    return aff, claim


def garry_claim(pid, idx):
    return dict(key=P + "gary-variant", person_id=pid, claim_type="identity",
                claim_text="A wartime OSS roster lists Hugh S. Garry. The correspondence with this index entry is plausible, not confirmed.",
                evidence_paraphrase="The archival roster gives the spelling Garry and the S initial; the printed index has Gary.",
                identity_match_assessment=GARRY_MATCH, match_notes=GARRY_MATCH,
                temporal_assessment="Wartime identity lead only; no prior occupation or assignment transferred.",
                source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
                sources=[idx, ref("directory"), ref("army", "Shared protected field; no Army occupation assigned", True)])


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (pid, name, box) in ROWS.items():
        idx = ref("index", f"PDF p. 163, row {row}, Box {box}; protected fields withheld", True)
        note = NOTES[row]
        identity = "ambiguous" if row in IDENTITY_REVIEW else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        match, count, reject = None, 1, None
        if row in ARMY:
            identity, status, count = "high_confidence", "occupation_only_found", 4
            match = ("The nonshared protected identifier and Army name agree with the printed index."
                     if row != 32 else
                     "The uncommon given and family names and nonshared protected identifier agree. The Army gives a C initial not present in the index.")
            aff, fact = army_observation(row, pid, idx, match)
            affiliations.append(aff)
            claims.append(fact)
        elif row in {22, 33}:
            match, count, reject = note, 2, note
        elif row == 6:
            identity, status, match, count, reject = "probable", "needs_identity_review", GARRY_MATCH, 3, note
            claims.append(garry_claim(pid, idx))
        if row == 29:
            count, reject = 2, note
        if row in {4, 7, 8, 11, 12, 16, 18, 21, 23, 25, 34, 38, 41, 42, 43, 44}:
            reject = note
        action = f"Check Box {box} for a dated predecessor, named employer, or independently corroborating identity clue. {note}"
        if row == 6:
            action = "Compare Box 263 and the separately indexed Gary/Hugo folder (PDF p. 220, row 28) with the original OSS board entry referenced by the roster, p. 11, item XXXVII. Retain both filings and withhold the Army occupational category pending corroboration."
        elif row == 29:
            action = "Check Box 264 and original wartime rosters for another identifier; then compare the older directory namesake before assigning any workplace."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="critical" if row in IDENTITY_REVIEW | PLAUSIBLE_ARMY else "high",
                            manual_review_required=identity not in {"confirmed", "high_confidence"}, next_action=action))
        alias = VARIANTS.get(row, name)
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'PDF p. 163 row {row}, Box {box}: "{name}" with OSS, wartime, occupation, employment and biography; '
                                         f'"{alias}" with archives.gov, CIA Reading Room, loc.gov and GovInfo domains.'),
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T02:00:32-05:00", completed_at="2026-11-29T02:03:25-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(reject is not None),
                             rejection_reasons=reject, research_notes=note + " Search listings alone are not evidence.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1073-page163-v1"))
    return dict(bundle_version="batch-1073-page163-v1", reviewer="Before OSS page 163 records review",
                sources=sources(), organizations=[], affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


def write_decisions():
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, cid in ARMY_DECISIONS:
            status = "plausible" if row in PLAUSIBLE_ARMY else "accepted"
            writer.writerow(("candidate_match", cid, status, f"PDF page 163 row {row}. " + NOTES[row],
                             "Before OSS page 163 reviewer", "army-page163-v1"))


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_decisions()
