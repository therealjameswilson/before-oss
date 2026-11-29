"""Page 194 Army comparators: retain occupational groups and keep identities distinct."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1091_page181_opening import DATE

P = "b1104-p194-army-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 194 Army evidence reviewer"
OUTPUT = ROOT / "research/evidence-page194-army_batch-1104_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1104_page194.csv"

# Rows with an agreed name and unique protected comparison field.
MATCHES = """7|b6fdeace-2b70-5b09-b595-05b57dd8dd6a|Warren Harlan|314|c9f2c814-d070-5c00-b6a7-502e1b8d9636|1942-09-30|103|171|Checker|The category does not identify what was checked, the industry or the employer.
15|be7bd86d-cade-5dea-8300-529a535ec67e|Harold C. Harlow|314|d7a2b93a-e059-5ae1-b6d8-9f13ec69c396|1941-08-01|222|172|Bellman or related work|The category does not name a hotel, club or organization. It is not attributed to the separately indexed Harold B. Harlow.
20|5916a4bc-75a4-5d07-b895-239fe93407c4|Leeland T. Harmon|314|f5194a30-90fb-527c-b833-0b34c51fa1be|1943-06-07|992|304|Student|The amended codebook labels 9–92 as student. It names no institution, degree or paid occupation.
24|7e7886b0-08d0-5bf1-b810-d875d9fbe48a|Harry Harms|314|f065ef73-b2e1-5702-85df-c6f914d7eec6|1942-06-12|471|173, 304|Jewelry, watchmaking, goldsmithing or silversmithing|This grouped code does not choose one trade, distinguish employee from self-employed or name a shop.
27|9b34333a-240f-5855-bff8-dfdc1ff36ea7|Norman J. Harp|314|939a1e83-626d-5846-9b6f-5f0dc624e167|1941-06-24|685|174|Welding or flame cutting|The 4/6–85 group does not identify a technique, factory, branch, or employer.
29|ea7296b0-350a-5e69-8832-f4fe5426228a|Francis A. Harper|314|00962cbc-509f-5c41-a282-5d49af01abe6|1943-02-11|097|177|Manager or official, not elsewhere classified|The broad group supplies no organization, industry, civil-service grade or title.
31|1b3b6ef4-dc0f-5ff4-a69a-1e0275006466|Lawrence M. Harper|314|3866515e-7123-5332-b285-6f2eba6e43bc|1942-10-13|992|304|Student|No school or academic program is named. Records for a similar Lawrence Harper with another middle initial are not applied.
34|4e314668-b412-58e5-b61e-f266e1f06730|David C. Harrell|314|513db8d0-c99e-5d7e-a59a-967102c5d679|1942-04-16|316|172|Farm hand on a general farm|The category does not name an owner, farm or employer and does not imply farm ownership.
43|43b4d29b-c9bb-5122-b7cc-f3e0f989debc|Joseph F. Harrington|315|428cfbbf-5b96-53c6-8b89-4adf3d6bf918|1943-04-02|202|172, 177|Private-household laundry work|The recorded code maps to the period private-family laundry category. The unusual observation is qualified pending independent corroboration; no household or employer is named.
45|4d40aeef-3e60-5b82-a878-34660f727675|Simon C. Harrington|315|1b174af9-2e9f-550b-a9c4-13566880d6a2|1942-11-24|788|175|Warehousing, handling or related work|The 5/7–88 category combines warehouse, storekeeping and freight handling work. This observation belongs to the first Simon C. Harrington filing only, backed by its nonshared field."""

MISMATCHES = """14|3904d17c-c34d-5acf-87c1-82c6088dc6ba|Harold B. Harlow|314|74ac7437-a48c-5516-80b7-0bde9753b8bc|probable|The official Army comparator reads Harry B. Harlow; the index reads Harold B. A comparison field agrees but no independent wartime record establishes a nickname or correction. Do not give this filing the separate Harold C. Harlow observation.
44|e3863b6c-f503-52e4-b0f0-4829e1412089|Leon M. Harrington|315|25ac43eb-b609-5c03-85d6-39c5491ab27d|rejected|The Army comparator has the same given name and middle initial but records the surname Harrison. No evidence establishes a relationship to the indexed Harrington; do not assign the Army occupation.
46|dba8b70e-ef25-5f39-bf15-102d6d4d7440|Simon C. Harrington|315|06125cbf-82bd-5e38-bb5b-b9fb816e87d1|rejected|The Army comparator on the shared protected field names Stephen H. Harrington, also independently indexed on page 195. Neither comparator makes the two Simon filings duplicates. Keep all three entities and assign no Stephen occupation to Simon."""


def build():
    sources = [dict(s, key=P + slug, access_date=DATE) for s, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(locator="Printed p. 194, Boxes 314–315; protected fields not reproduced",
                      archival_identifier="RG 226, Entry A1-224")
    sources[3].update(locator="Physical PDFs pp. 171–175, 177 and amended p. 304; civilian occupational headings")
    people, affiliations, claims, attempts, decisions = [], [], [], [], []

    def ref(key, locus=None, relation="context_only"):
        return dict(source_key=P + key, locator_override=locus, support_type=relation)

    def outcome(pid, row, box, name, identity, status, rationale, notes, refs, rejected):
        action = f"Read Box {box} for a corroborating record and a dated named employer, school or prior assignment."
        if row == "46":
            action = "Compare Box 315 filings for both Simon C. Harrington entries and the adjacent Stephen H. Harrington without transferring identifiers or occupations."
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=rationale,
                           research_status=status, archival_review_priority="high", manual_review_required=True,
                           next_action=action))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'PDF p. 194/{row}, Box {box}, "{name}": official Army comparator, grade and dated civilian code; variants and period discovery.',
                             query_variant_type="official_army_and_civilian_role_comparison", attempt_number=1,
                             started_at=DATE + "T14:28:00-05:00", completed_at=DATE + "T14:38:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), research_notes=notes, next_action=action,
                             candidate_sources_rejected=int(rejected), rejection_reasons=notes if rejected else None,
                             research_agent_version=VERSION))

    for line in MATCHES.splitlines():
        row, pid, name, box, cid, date, code, loc, occupation, note = line.split("|")
        rationale = "The index name and a nonshared protected field agree with the official Army entry."
        if row == "45":
            rationale += " This is the Simon filing with a separate comparison field; other filings remain distinct."
        decisions.append((cid, "accepted", rationale))
        refs = [ref("index", f"Printed p. 194, row {row}, Box {box}"), ref("army", f"{date} name, date and civilian-code entry", "supports"),
                ref("tech", "Army entry and civilian occupation fields"), ref("code", f"Physical PDF p(s). {loc}; category {code}", "supports")]
        chronology = "This is a category observed at Army entry, not a dated civilian employment interval or evidence of the immediate predecessor to OSS."
        confidence, visibility = ("medium", "publish_qualified") if row == "43" else ("high", "published")
        key = P + "entry-" + row
        relation = "student" if code == "992" else "unknown"
        affiliations.append(dict(key=key, person_id=pid, relationship_type=relation,
                                 role_title=occupation, occupation=occupation if relation == "unknown" else None,
                                 start_date=date, end_date=date, date_precision="Army-entry observation only",
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 claim_confidence=confidence, source_quality=A, publication_status=visibility, research_notes=chronology))
        sentence = (f"The {date} Army entry records the civilian category {occupation.lower()}." if row != "43" else
                    f"The {date} Army entry contains a code for private-household laundry work; the occupation needs corroboration.")
        claims.append(dict(key=P + "claim-" + row, person_id=pid, affiliation_key=key, claim_type="occupation",
                           claim_text=sentence, evidence_paraphrase=note, identity_match_assessment=rationale, match_notes=rationale,
                           temporal_assessment=chronology, source_quality=A, claim_confidence=confidence,
                           publication_status=visibility, sources=refs))
        outcome(pid, row, box, name, "high_confidence", "occupation_only_found", rationale, note, refs, False)

    for line in MISMATCHES.splitlines():
        row, pid, name, box, cid, decision, note = line.split("|")
        decisions.append((cid, decision, note))
        refs = [ref("index", f"Printed p. 194, row {row}, Box {box}"), ref("army", "Candidate on a protected comparison field only")]
        rationale = ("The comparison field repeats across different indexed names. An independent identity bridge is still required."
                     if row == "46" else "The comparison field agrees but the names differ; an independent identity bridge is still required.")
        claims.append(dict(key=P + "mismatch-" + row, person_id=pid, claim_type="identity",
                           claim_text="The Army comparison does not identify a civilian occupation for this filing.",
                           evidence_paraphrase=note, identity_match_assessment=rationale, match_notes=rationale,
                           temporal_assessment="No occupational or employment sequence is assigned.",
                           source_quality=A, claim_confidence="low", publication_status="withheld_low_confidence", sources=refs))
        outcome(pid, row, box, name, "probable" if decision == "probable" else "ambiguous", "needs_identity_review",
                rationale, note, refs, decision == "rejected")

    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=sources, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, verdict, reason, REVIEWER, 1) for cid, verdict, reason in decisions)
