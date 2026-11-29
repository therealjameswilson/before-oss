"""Reproduce page 202's Army decisions and a directly observed Charlotte job."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1112-p202-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page202-army_batch-1112_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1112_page202.csv"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
TIMING = "This is a dated Army-entry observation, not an employment interval or an OSS appointment date."
C = "C_reputable_contemporary_or_scholarly"
SHOP = "0e78dcb2-03ce-5251-8375-0653afc5cf5b"
HEMMING_OTHER = "6c6db29d-b3cf-51c9-b3f6-63bee36b3b03"
HEMMING_GROUP = "p202-george-t-hemming-b326"
CHARLOTTE = "https://archive.org/details/millerscharlotte31unse/page/n349/mode/1up"
SHOP_IDENTITY = (EXACT + " The 1931 directory records the same given name, middle initial and surname, "
                 "the same specialized trade, and Charlotte, Mecklenburg County, the county recorded on the Army entry.")
SHOP_TIMING = ("The 1931 directory is a dated observation specifically at Villa Heights Shoe Shop. The 1944 "
               "Army entry corroborates the trade but does not name the shop or establish continued employment there.")

# Printed row, entity, indexed name, candidate, Army date, code, physical reference page, role.
OCCUPATIONS = """1|36a88607-09b2-53d6-9a0b-ffc0f6f8feaf|Charles J. Heitzman Jr.|651e3b44-74e8-58b7-9dde-1879f38a8f06|1942-10-14|3-07|172|Animal or livestock farmer
19|ec6d0e25-eb95-53c5-95cc-6f2e34a7533d|Francis G. Heller|309cca2b-a7cf-5884-9dda-d9a842c0895a|1943-05-14|0-72|171|Retail manager
20|100945b4-3d29-5454-8cf7-c6cf6b05acd0|Henry R. Heller Jr.|2fdfd6ad-c2ca-5d96-abc6-289e10f57847|1942-09-21|1-27|171|Post office clerk
29|197a893d-93f3-585f-91d8-509ef62322c1|Fred L. Helm|1c51bd02-c0b2-5b12-9ed4-cb9451adaa1d|1942-08-11|4-48|173|Printing pressman or plate printer
32|0e78dcb2-03ce-5251-8375-0653afc5cf5b|Baxter L. Helms|277bc87b-d8ad-5690-afc7-7b3d51ec0aa7|1944-03-17|4-60|173|Shoemaker or shoe repairer outside a factory
37|b9a19b2e-031b-59d7-89c4-36538e7cbf17|John O. Hemard|e8ae3309-e59a-52d4-bfb6-4d6c851d387f|1942-02-25|1-31|171|Express messenger or railway mail clerk
42|73f3068d-3791-505c-b345-cb20c0a607ed|William F. Hemmenway|1cd28b5d-a6b0-5c38-b5fd-4f49e4816897|1941-11-19|7-99|175|Apprentice, specific trade unstated
44|7e549a00-2c36-5fce-9648-39c4ecd19e5b|George T. Hemming|94ee21dd-af7e-5703-8169-b10cdc3c3ec3|1942-03-12|5-94|175|Construction foreman
46|4129ead4-67f6-5297-8d73-a840f15b09a2|Joseph A. Hemond|d0450406-2f0f-523c-99ff-eac685da3e82|1942-12-29|4-75|173|Machinist"""

OCCUPATION_NOTES = {
    1: "The form does not identify a farm or distinguish self-employment from paid work.",
    19: "The other Francis Heller filing has a different printed middle initial. This result is not transferred to that filing.",
    20: "A later trade-journal family reference does not name the relevant post office or document an earlier firm.",
    29: "The group supplies neither a pressroom, publisher nor a named employer.",
    32: "The Army field describes a trade, not the shop named in the separate 1931 directory.",
    37: "A 1954 Louisiana federal nomination is not evidence of his prewar workplace.",
    42: "This is the residual apprenticeship group; the entry does not specify a trade, school or employer.",
    44: "Only this filing has the protected-field match; no finding is copied to the adjacent same-name filing.",
    46: "The machine shop and employer are not named; later namesakes do not identify them.",
}

HOLDS = """2|22cd2026-893f-5d96-be62-2e8ac7ba0a9e|Harry Heitzner|b5799e09-2580-5db3-92d9-2a1275299bc4|1943-07-28|586|The comparison is strong but no exact period definition for 586 was verified; do not infer a job from adjacent codes.
22|fc2db5cc-62a0-5a20-a340-b5d44d755dcc|Peter N. Heller|e3c2f134-6728-59ba-8850-5e45fcaa9918|1942-10-13|068|The checked table jumps from 0-67 to 0-69. Do not transfer an adjacent profession or a name-only biography.
36|adbd8bc8-3f7d-58e8-a567-2be36e93bbe6|Elmer Helton|5b92b526-3111-5a11-9da1-7d99a69c6fdd|1943-04-20|590|The exact 590 classification was not substantiated under the applicable period reference. No employer or occupation is inferred.
39|f95c915e-e8c9-5b9d-aedf-42b38ba5b3b8|James L. Hemcher|307a11df-8a61-563f-8b3f-07b0ee15849b|1943-02-04|993|This is not the later student code 992. The entry cannot be interpreted as unemployment or a specific occupation.
43|661ceeb7-ab9f-5786-8862-e49cfafe313f|Allen T. Hemmerle|c6d90098-6985-51c7-816b-9bb98eb39410|1943-02-15|533|The Army and memorial evidence are consistent with wartime Army service, but neither identifies a prior employer. An exact period definition for 533 was not verified."""


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 202, Boxes 325–326", archival_identifier="RG 226, Entry A1-224, Boxes 325–326",
                      rights_notes="The adjacent George T. Hemming filings remain separate. Protected fields remain private.")
    sources[2]["locator"] = "Physical pp. 44–46 and 65; forms and TM 12-305 §11(b)(3)"
    sources[3]["locator"] = "Physical pp. 43 and 170–175; county crosswalk and civilian occupation groups"
    sources.append(dict(source(P+"charlotte", CHARLOTTE, "Miller's Charlotte, North Carolina City Directory, 1931",
                               "Piedmont Directory Company", "Piedmont Directory Company; Internet Archive scan",
                               "1931", "Printed p. 370, second entry in left column; scan leaf 349", C), access_date=DATE))
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    orgs = [dict(key=P+"shop", canonical_name="Villa Heights Shoe Shop", historical_name="Villa Heights Shoe Shop",
                 organization_type="Shoe repair shop", sector="business_and_industry", city="Charlotte",
                 state_or_region="North Carolina", country="United States",
                 normalization_notes="Name is transcribed from the 1931 directory; no successor or ownership is inferred.")]

    def ref(k, locator=None, support="context_only"):
        return dict(source_key=P+k, locator_override=locator, support_type=support)

    def refs(row, date=None):
        box = 325 if row <= 17 or row == 34 else 326
        out = [ref("index", f"Printed p. 202/{row}, Box {box}")]
        if date:
            out.append(ref("army", f"Entry dated {date}; identity comparison", "supports"))
        return out

    def reviewed(row, pid, name, identity, disposition, note, references, *, rejected=0, variants=None):
        box = 325 if row <= 17 or row == 34 else 326
        action = f"Examine Box {box} for employment and the individual OSS chronology."
        if row == 32:
            action += " Check later Charlotte directories for the last civilian role."
        if row in (44, 45):
            action += " Compare both George T. Hemming jackets rather than carrying findings across."
        update = dict(person_id=pid, identity_status=identity,
                      identity_evidence=(SHOP_IDENTITY if row == 32 else EXACT) if identity == "high_confidence" else note,
                      research_status=disposition, manual_review_required=True,
                      archival_review_priority="medium" if row == 32 else "high", next_action=action)
        if variants:
            update["name_variants"] = variants
        if row in (44, 45):
            update["possible_duplicate_group"] = HEMMING_GROUP
        people.append(update)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 202/{row}: "{name}"; Army source comparison, applicable coding instructions and career evidence.',
                             query_variant_type="page202_reviewed_army_civilian_field", attempt_number=1,
                             started_at=DATE+"T18:48:00-05:00", completed_at=DATE+"T18:54:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(references),
                             candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None,
                             research_notes=note, next_action=action, research_agent_version=VERSION))

    def claim(row, pid, kind, text, note, references, *, linked=None, confidence="high",
              pub="published", identity=EXACT, timing=TIMING, quality=A):
        claims.append(dict(key=P+str(row), person_id=pid, affiliation_key=linked, claim_type=kind, claim_text=text,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=pub,
                           match_notes=identity, sources=references))

    def observation(row, pid, date, title, *, student=False):
        key = P+f"observation-{row}"
        pub = "published" if date < "1942-06-13" else "publish_qualified"
        affiliations.append(dict(key=key, person_id=pid, relationship_type="student" if student else "unknown",
                                 role_title=title, occupation=None if student else title, start_date=date, end_date=date,
                                 date_precision="Single Army observation; not an employment or attendance interval",
                                 pre_oss_temporal_basis="documented_prewar" if pub == "published" else "temporal_relation_uncertain",
                                 identity_confidence="high_confidence", source_quality=A,
                                 claim_confidence="high", publication_status=pub, research_notes=TIMING))
        return key, pub

    for line in OCCUPATIONS.splitlines():
        row, pid, name, cid, date, code, page, role = line.split("|")
        row = int(row)
        r = refs(row, date) + [ref("tech", "Army-entry civilian field"), ref("codes", f"Physical p. {page}; code {code}", "supports")]
        all_refs = r + [ref("charlotte")] if row == 32 else r
        note = OCCUPATION_NOTES[row]
        reviewed(row, pid, name, "high_confidence", "documented_prewar_employer_found" if row == 32 else "occupation_only_found",
                 SHOP_TIMING if row == 32 else note, all_refs, rejected=int(row in (19, 20, 37)))
        key, pub = observation(row, pid, date, role)
        claim(row, pid, "occupation", f"The Army entry dated {date} lists the civilian group {role.lower()}.",
              f"The applicable code is {code}. {note}", r, linked=key, pub=pub)
        decisions.append((cid, "accepted", EXACT))

    key = P+"named-employment"
    affiliations.append(dict(key=key, person_id=SHOP, organization_key=P+"shop",
                             organization_name_as_found="Villa Heights Shoe Shop", relationship_type="employment",
                             employer_name_status="named", role_title="Shoe repairer", occupation="Shoe repairer",
                             date_precision="Listed in 1931; exact tenure unknown", city="Charlotte",
                             state_or_region="North Carolina", country="United States", pre_oss_temporal_basis="documented_prewar",
                             identity_confidence="high_confidence", source_quality=C, claim_confidence="high",
                             publication_status="published", research_notes=SHOP_TIMING))
    claim("shop", SHOP, "other_pre_oss_affiliation",
          "Baxter L. Helms was listed as a shoe repairer at Villa Heights Shoe Shop in 1931.",
          SHOP_TIMING, refs(32, "1944-03-17") + [ref("charlotte", support="supports"),
          ref("codes", "Physical pp. 43 and 173; Mecklenburg County and shoe trades")],
          linked=key, identity=SHOP_IDENTITY, timing=SHOP_TIMING, quality=C)

    for line in HOLDS.splitlines():
        row, pid, name, cid, date, code, note = line.split("|")
        row = int(row)
        r = refs(row, date) + [ref("tech", f"Civilian field {code}; applicability review")]
        reviewed(row, pid, name, "high_confidence", "requires_archival_review", note, r, rejected=int(row == 22))
        claim(row, pid, "identity", EXACT, note, r)
        decisions.append((cid, "accepted", note))

    pid, day = "8cf44f84-dc45-50ed-ada5-8af1a06cfd21", "1943-06-15"
    r = refs(35, day) + [ref("tech", "Physical p. 65; TM 12-305 (May 1, 1943) §11(b)(3)", "supports")]
    note = "The June 1943 record is later than the applicable May 1943 instruction for aggregated student code 992. No school or OSS transfer date is supplied."
    reviewed(35, pid, "Henry A. Helske", "high_confidence", "needs_temporal_review", note, r)
    key, pub = observation(35, pid, day, "Student (institution not named)", student=True)
    claim(35, pid, "other_pre_oss_affiliation", "The June 1943 Army entry records civilian student status.", note, r, linked=key, pub=pub)
    decisions.append(("6fb6b1c9-6b4d-5b03-9eb4-47aa373d2e1d", "accepted", EXACT))

    pid, day = "cf1f2694-cdf6-523a-acac-91f83b36b4d8", "1941-07-09"
    r = refs(34, day)
    note = ("The Army spells the surname Helinski. The same given name, initial and protected field support a possible "
            "letter transposition, but period cemetery and namesake evidence do not prove the link. No civilian code is assigned.")
    reviewed(34, pid, "John J. Helsinki / John J. Helinski", "probable", "needs_identity_review", note, r, rejected=1)
    claim(34, pid, "identity", "Helinski is a possible surname variant requiring review.", note, r,
          confidence="low", pub="withheld_low_confidence", identity=note)
    decisions.append(("0a4e4077-ea4b-5247-9fda-797fa4e2edd9", "probable", note))

    r = [ref("index", "Printed p. 202/44–45, Box 326; separate protected fields")]
    note = ("The adjacent same-name filing prints a different protected field. The Army record supports only p. 202/44. "
            "No transfer of the construction occupation or merger is justified.")
    reviewed(45, HEMMING_OTHER, "George T. Hemming", "ambiguous", "needs_identity_review", note, r, rejected=1)
    claim(45, HEMMING_OTHER, "identity", "The two George T. Hemming filings are unresolved as a possible duplicate.",
          note, r, identity=note, confidence="medium", pub="publish_qualified")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 202 Army and directory reviewer",
                sources=sources, organizations=orgs, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, bundle["reviewer"], VERSION)
                         for cid, decision, note in decisions)
