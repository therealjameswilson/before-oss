"""Review page 223's independently verified Army field comparisons."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT

DATE = "2026-11-30"
P = "b1133-p223-army-"
OUTPUT = ROOT / "research/evidence-page223-army_batch-1133_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1133_page223_army.csv"
REVIEWER = "Before OSS page 223 Army comparison reviewer"
MATCH = "The exact indexed name and a nonshared protected field agree with the dated official Army entry."

# Observation date, contemporary occupation code and physical page of the
# reference volume. An empty role indicates a hold, not unpublished employment.
ROWS = (
    (7, 360, "Jack D. Hyatt", "55593c78-a73d-5d63-987a-20d9aa16132c",
     "05ac7ca2-411b-5bde-8090-3d243f37a50e", "1941-09-17", "170", 171, "Sales clerk",
     "The classification establishes a sales-clerk category but does not identify a retailer, product, or named employer."),
    (9, 360, "Eugene N. Hyde", "4e9468a9-f17e-55b9-b0cf-77657f74bee9",
     "0d05cc04-408a-5c22-b8cb-e9804510ff77", "1942-03-26", "068", 171, "Semiprofessional occupation, not elsewhere classified",
     "This residual code is not a named trade or a professional credential, and it supplies no employer."),
    (13, 361, "Louis G.V. Hyde", "82de73a0-a94d-5511-ad93-47d6ddda4f97",
     "6958de2b-2512-5c58-9072-75706b0ccb9b", "1942-02-06", "002", 170, "Actor",
     "Both middle initials align. The private grade on the earlier record can coexist with the index's later second-lieutenant grade. "
     "The clipped alternate-field note is not a separate match; no theatre, studio, role title or commission date is established."),
    (16, 361, "Harry V. Hyder Jr.", "cce6f057-2c37-5dad-b09b-4c5ddf8f63b4",
     "05b93e13-6ffb-51ec-9b6a-89365aded86a", "1942-09-01", "137", 171, "Stenographer or typist",
     "The surname, V. initial, junior suffix and protected field agree. The code gives alternatives and no office or employer. "
     "It is dated to Army entry; its exact sequence relative to any earlier intelligence work remains unproved."),
    (19, 361, "William H. Hylan", "d1aa7295-a979-5f7f-b655-a114012778f8",
     "f9133b3d-c5d3-51ed-a572-14abc6885d7b", "1941-07-18", "175", 171, "Salesperson",
     "Retain Hylan rather than Hyland. The classification gives neither a product nor an employer."),
    (27, 362, "Daniel L. Iannotti", "54053e13-0262-5cff-af05-6e940a6ac2db",
     "675758a2-0d98-501c-9a31-51450c8eca94", "1943-04-09", "137", 171, "",
     "The code groups stenographers and typists. The Army entry does not establish when this individual began OSS work, "
     "and the name searches did not identify an employing office."),
    (28, 362, "John Iarocci", "c620ba3c-c78a-5ec5-a8f3-987d303831cc",
     "c7db6d86-b1b5-5498-9d65-b652bf851072", "1943-03-09", "735", 174, "",
     "The category is routemen; no carrier, merchant or route is named. No independently dated OSS start precedes or follows "
     "this Army record in the evidence reviewed."),
    (30, 362, "Kai I. Ibsen", "16b2fe3e-434e-52c2-a231-001877c7b042",
     "dafb2e40-a596-52a7-b08a-dd69913f0967", "1943-04-16", "101", 171, "",
     "The code covers bookkeepers and cashiers except bank cashiers; it cannot be narrowed to an exact role. "
     "The listed private first class grade does not independently date his OSS start."),
    (36, 362, "Samiru Ikari", "9178a40f-3dc0-5d50-a937-ebc95eaf0af3",
     "b4297783-b701-5723-a76a-c93e89bfddad", "1943-06-02", "757", 174, "",
     "The civilian category covers laundering, cleaning, dyeing and pressing. The 1943 record is not independently bounded "
     "against OSS. The veterans association's Robert S. Ikari listing has a different protected field and is not attached."),
)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index, key=P + "index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 360–362",
             locator="Printed p. 223; row and box supplied on the claim"),
        dict(army, key=P + "army", access_date=DATE, locator="ASNEF.FIN.DAT; protected field comparison on printed p. 223"),
        dict(codes, key=P + "codes", access_date=DATE, locator="Physical pp. 170–174, three-digit occupational groups"),
    ]
    updates, attempts, affiliations, claims, decisions = [], [], [], [], []
    for n, box, name, pid, cid, date, code, page, role, limit in ROWS:
        action = (f"Review Box {box} for a dated OSS intake, predecessor and named employer. "
                  "The Army occupational group alone does not supply those details.")
        identity = MATCH
        if n == 13:
            identity += " Both middle initials align."
        if n == 16:
            identity += " The junior suffix also matches."
        updates.append(dict(
            person_id=pid, identity_status="high_confidence", identity_evidence=identity,
            research_status="occupation_only_found" if role else "needs_temporal_review",
            next_action=action, archival_review_priority="medium", manual_review_required=True,
        ))
        attempts.append(dict(
            key=P + f"attempt-{n}", person_id=pid, source_adapter="manual_primary_source_review",
            attempt_number=1, started_at=DATE + "T03:50:00-05:00", completed_at=DATE + "T03:57:00-05:00",
            query_text=f"Printed p. 223/{n}: {name}; verified Army field and occupational code; exact-name period follow-up.",
            query_variant_type="protected_field_and_civilian_code", outcome="source_reviewed", sources_reviewed=3,
            research_notes=f"Army entry dated {date}, category {code}, contemporary codebook physical p. {page}. {limit}",
            rejection_reasons=limit, next_action=action, research_agent_version=P + "v1",
        ))
        decisions.append((cid, "accepted", identity + " Identity accepted for the Army comparison only. " + limit))
        if not role:
            continue
        basis = "temporal_relation_uncertain" if n == 16 else "documented_prewar"
        confidence = "medium" if n == 16 else "high"
        pub = "publish_qualified" if n == 16 else "published"
        timing = f"This is a dated civilian occupation field at Army entry ({date}), not a job interval or OSS transfer date. {limit}"
        key = P + f"occupation-{n}"
        affiliations.append(dict(
            key=key, person_id=pid, occupation=role, role_title=role, relationship_type="unknown",
            start_date=date, date_precision="Day of Army entry observation; not a job start or end date",
            pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
            claim_confidence=confidence, source_quality=A, publication_status=pub, research_notes=timing,
        ))
        claims.append(dict(
            key=key + "-claim", person_id=pid, affiliation_key=key, claim_type="occupation",
            claim_text=f"The Army entry for {name} records the civilian category {role.lower()} on {date}.",
            evidence_paraphrase=f"The dated Army row records code {code}; the contemporary codebook defines that category.",
            identity_match_assessment=identity, temporal_assessment=timing, match_notes=identity,
            claim_confidence=confidence, source_quality=A, publication_status=pub,
            sources=[dict(source_key=P + "index", locator_override=f"Printed p. 223/{n}, Box {box}", support_type="context_only"),
                     dict(source_key=P + "army", locator_override=f"Army entry dated {date}; protected number omitted"),
                     dict(source_key=P + "codes", locator_override=f"Physical p. {page}, code {code}")],
        ))
    return dict(bundle_version=P + "v1", reviewer=REVIEWER, sources=sources, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, reason, REVIEWER, P + "v1")
                         for cid, decision, reason in decisions)
