"""Review eight exact, nonshared Army-enlistment leads on p. 169."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1078_gilboy_bundle import DATE

P = "b1079-p169-army-"
OUTPUT = ROOT / "research/evidence-page169-army-opening_batch-1079_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1079_opening.csv"
ROWS = [
    (9, "70c972f0-d231-56a3-a483-78f5a131e1aa", "Clarence H. Gill", 272, "52681087-c509-592d-8956-8f7644737e98", "1943-10-01",
     "316", "farm hand on a general farm", 172, "The Army field names no farm, county, landowner or employer."),
    (13, "f44a3d85-0199-5c06-956e-b737ac2d9bf0", "William C. Gill", 273, "0853ee7f-dd0b-5302-8c69-0af069509527", "1942-09-15",
     "794", "machinist's apprentice", 175, "No shop, industrial employer, union or training program is named; the indexed technician grade is not a civilian occupation."),
    (21, "57aefdf1-331e-52f9-82ee-28fa9e502e94", "Francis R. Gillespie", 273, "c51ee35e-a7f9-5af2-ab59-1d875f1aa484", "1942-12-23",
     "137", "stenographer or typist", 171, "The category does not select one role, employer or industry. Near-name military and obituary results do not narrow the employer."),
    (25, "c94bec11-5109-56d3-b881-7e125871beb4", "Harvey A. Gillespie Jr.", 273, "0fc9729d-2da5-57b1-aebc-9b9f038e44f3", "1943-03-18",
     "736", "chauffeur or driver of a bus, taxi, truck, or tractor", 174, "The Army name preserves the Junior suffix. The older same-name lead does not corroborate the Junior filing, and the vehicle or employer is unspecified."),
    (31, "a016e362-0871-5b1c-9539-28a7cda3d66d", "Lloyd C. Gillman", 273, "8236801b-fc88-581e-86dc-f0a5d641cb64", "1943-07-09",
     "736", "chauffeur or driver of a bus, taxi, truck, or tractor", 174, "The field names neither the employer nor the kind of vehicle; do not normalize Gillman to Gilman."),
    (36, "79ee40a4-a1b4-5adb-9d6d-8450e5d75e19", "Thomas J. Gilmartin Jr.", 273, "94785a07-c6b3-52d8-9c8b-611f31e80ff5", "1942-01-19",
     "295", "elevator operator", 172, "The agency and workplace are not known. The later Thomas P. Gilmartin Jr. is a different middle initial and not assigned."),
    (39, "bd926ce5-dbd1-5360-b7d0-3259b39ed28e", "Charles H. Gilmore", 274, "bc5b16cf-9e8b-5550-b3d8-1ecb15858049", "1942-10-15",
     "072", "retail manager", 171, "The Army category names no store. Same-name and near-name military results do not independently supply a civilian employer."),
    (42, "e2fdaee4-65f2-5b97-b115-635b7fd827a7", "Martin J. Gilmore", 274, "3afd4d0d-9075-5c0d-a00a-8cb4973d489e", "1942-10-21",
     "185", "sales agent, except sales to consumers", 175, "The source does not name goods, business, location or work arrangement."),
]
MATCH = "The exact full indexed name and a nonshared protected field agree with the Army entry."
TIMING = "The date is the Army-entry observation only, not proof of an employment interval or an immediate predecessor to OSS."


def source_link(key, locator=None, *, context=False):
    return dict(source_key=P + key, locator_override=locator,
                support_type="context_only" if context else "supports")


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE, locator=locator)
               for item, slug, locator in zip(official_sources(), ("index", "army", "tech", "codes"), (
                   "PDF p. 169, selected rows; Boxes 272–274; identifiers withheld",
                   "ASNEF.FIN.DAT; exact nonshared comparison for p. 169",
                   "Physical PDF pp. 44–46, Army name, date and occupation fields",
                   "Code No. 30; physical PDF pp. 171–175, numeric and alphabetical arrangements",
               ), strict=True)]
    affiliations, claims, updates, attempts = [], [], [], []
    for row, pid, name, box, _cid, day, code, role, page, note in ROWS:
        key = P + str(row)
        action = f"Compare Box {box} with independently dated civilian employment records. The Army category is only an occupation lead."
        affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=role, occupation=role,
                                 start_date=day, end_date=day, date_precision="Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                                 claim_confidence="medium", source_quality=A, publication_status="publish_qualified", research_notes=TIMING))
        claims.append(dict(key=key, person_id=pid, affiliation_key=key, claim_type="occupation",
                           claim_text=f"The {day} Army entry gives the civilian category: {role}.",
                           evidence_paraphrase=f"Army civilian category {code}; no named employer appears in this field.",
                           identity_match_assessment=MATCH, temporal_assessment=TIMING, match_notes=MATCH,
                           source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
                           sources=[source_link("index", f"p. 169 row {row}, Box {box}", context=True),
                                    source_link("army", f"Army entry {day}; protected field withheld"),
                                    source_link("tech", context=True), source_link("codes", f"Physical PDF p. {page}; group {code}")]))
        updates.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=MATCH,
                            research_status="occupation_only_found", archival_review_priority="high",
                            manual_review_required=False, next_action=action))
        attempts.append(dict(key=key, person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'PDF p. 169 row {row}; "{name}" with Army, wartime year and civilian {role}; review exact and nonshared Army lead.',
                             query_variant_type="army_occupational_source_and_civilian_discovery",
                             started_at=DATE + "T04:09:10-05:00", completed_at=DATE + "T04:10:45-05:00",
                             outcome="source_reviewed", sources_reviewed=4, candidate_sources_rejected=int(row in {21, 25, 36, 39}),
                             rejection_reasons=note if row in {21, 25, 36, 39} else None,
                             research_notes=note, next_action=action, attempt_number=1,
                             research_agent_version="before-oss-b1079-army-opening-v1"))
    return dict(bundle_version="batch-1079-army-opening-v1", reviewer="Before OSS page 169 Army reviewer",
                sources=sources, affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ROWS:
            writer.writerow(("candidate_match", row[4], "accepted", MATCH, "Before OSS page 169 reviewer", "army-page169-opening-v1"))
