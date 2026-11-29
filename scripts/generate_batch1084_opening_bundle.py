"""Checkpoint initial archival and Army comparisons for NARA index page 174."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1078_gilboy_bundle import DATE
from scripts.generate_batch1083_opening_bundle import MATCH

P = "b1084-p174-opening-"
REVIEWER = "Before OSS page 174 opening reviewer"
OUTPUT = ROOT / "research/evidence-page174-golumban-goodnight-opening_batch-1084_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1084_opening.csv"
ARMY = (
    (7, "9f36dfbd-02f8-5d3b-9865-5d6cfd67e337", "Michael Golumban", 281, "a60d1556-69f5-5c63-be93-d9a96d330391", "1943-05-17", "573", 175,
     "crane, derrick, hoist or shovel operator", "The machinery group does not establish the machine, work site or company. Other similarly spelled civil and community-index leads did not name an employer."),
    (15, "f6a86f80-25a5-5bed-9bc7-e89486f29e5f", "Gavin W. Gonzalez", 281, "078e93d7-0dc1-5073-bb0f-4d74ad6f679e", "1942-08-04", "105", 171,
     "general office clerk", "The code does not identify an office or employing institution. A modern name hit does not corroborate the wartime person. The adjacent Gavin G. Gonzalez remains separate."),
    (19, "1732b203-17bd-5b70-b671-e3487c2ebe48", "Glenn C. Good", 281, "f14b1deb-2ebb-5182-8f3b-3a56c5d86770", "1943-02-05", "111", 171,
     "railroad clerk, not elsewhere classified", "The Army code names no railroad or station. Other same-name and directory leads lack an independent wartime match."),
    (22, "8876b2de-99d2-5f80-94d8-4cca8d84907b", "William S. Good", 281, "53be3ad7-253f-5ad6-ad62-d8ffb7f7fbd4", "1942-11-11", "865", 173,
     "glass and glass products manufacturing work", "The Army code does not name a factory, employer or product. William F. Good is a separately printed filing."),
    (23, "de5579d9-80a5-5b4e-9a58-f8017601fea0", "Woodrow W. Good", 281, "caa12dff-f240-5478-90a7-21a79351c7d9", "1941-05-23", "448", 173,
     "printing press operator or plate printer", "The combined Army category does not distinguish the work or identify the plant. Period military searches did not establish a prior named employer."),
    (25, "22b0790d-63e9-5941-a37e-52bdc141c18d", "Merrill R. Goodall", 281, "080cd1b4-981e-59d3-9979-e65ee97f7332", "1942-10-23", "069", 171,
     "semiprofessional occupation, not elsewhere classified", "This broad classification names neither a profession nor an employer. Similar local and service records do not identify the R-initial person independently."),
    (34, "7b07e67b-b3bf-5bc5-96e6-e9069e0e12f2", "Alfred F. Goodman", 282, "668560d9-0b71-58c0-9c84-d1d747d158b6", "1943-03-30", "992", 304,
     "student", "Military and civil index leads with the first and last name do not independently establish a school for the F-initial entry."),
    (36, "34be180a-fddb-5828-a1eb-aaec8633e3df", "Harold Goodman", 282, "15fb2e43-1f43-50d3-9182-47b5f817dab5", "1943-02-25", "992", 304,
     "student", "No school appears in the Army category. Do not assign the Harvard memorial and other same-name school and service hits on name alone."),
    (43, "6cd9ba4a-492c-53e0-b9cb-95ba87ef2508", "Robert J. Goodman", 282, "42ca83c3-ed27-55ef-ab0b-7e29b2b6e52c", "1942-10-09", "039", 171,
     "professional occupation, not elsewhere classified", "The broad code gives no named profession, employer or license. Same-name wartime roster and memorial results did not establish an independent match."),
    (44, "54ac5e9c-8d2e-5a95-b291-0f5c7c1c6830", "Warren E. Goodnight", 282, "6b47dc5f-dff5-5000-b3be-e978242b4924", "1943-06-29", "992", 304,
     "student", "No school is named. Initial-free wartime and newspaper hits did not establish enrollment at a specific institution."),
)
GOMBEDA = ("426c5f91-777a-5f05-86b5-85fbf1a4b1f0", "d2f0d19d-6ace-5d35-a6a9-fccf6b0ee485")
GOODFRIEND = "61ec5003-6ae0-5dbd-aa3d-142b43064872"


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 281–282", locator="Printed PDF p. 174")
    sources[1].update(locator="ASNEF.FIN.DAT; matched dates and protected fields compared privately")
    sources[3].update(locator="Code No. 30 and amended student category, physical PDF pp. 171, 173, 175 and 304")
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, identity, identity_note, status, query, note, next_action, checked, rejected=0):
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=identity_note, research_status=status,
                            manual_review_required=identity != "high_confidence", archival_review_priority="high", next_action=next_action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=query, query_variant_type="named_period_and_archival_employment_review",
                             started_at=DATE + "T05:36:20-05:00", completed_at=DATE + "T05:41:00-05:00",
                             outcome="source_reviewed", sources_reviewed=checked, candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=next_action,
                             attempt_number=1, research_agent_version="before-oss-b1084-page174-opening-v1"))

    for row, pid, name, box, _cid, date, code, page, role, note in ARMY:
        key = P + f"army-{row}"
        common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium", publication_status="publish_qualified")
        student = role == "student"
        temporal = "The dated category is an Army-entry observation, not a job or school interval or proof of the last posting before OSS."
        affiliations.append(dict(common, identity_confidence="high_confidence", relationship_type="student" if student else "unknown",
                                 role_title=role, occupation=role, start_date=date, end_date=date, date_precision="Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=temporal))
        claims.append(dict(common, affiliation_key=key, claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The {date} Army entry records the civilian category: {role}.",
                           evidence_paraphrase=f"The Army entry gives civilian category {code}. {note}", identity_match_assessment=MATCH,
                           match_notes=MATCH, temporal_assessment=temporal, sources=[
                               ref("army", f"Army entry date {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}, category {code}"),
                               ref("tech", context=True), ref("index", f"Printed PDF p. 174 row {row}, Box {box}", context=True),
                           ]))
        record(row, pid, "high_confidence", MATCH, "occupation_only_found",
               f'"{name}" and uninitialed forms with wartime OSS, Army, and {role}; official Army entry and codebook.', note,
               f"Compare Box {box} with independently dated {'school' if student else 'work'} records and verify the OSS entry sequence.", 3)

    note = ("The Army entry agrees with the indexed name and a nonshared protected field but is dated September 23, 1946. "
            "A post-OSS observation cannot stand for an earlier occupation. Civil index and surname discovery did not identify dated earlier work.")
    record(8, GOMBEDA[0], "high_confidence", MATCH, "needs_temporal_review",
           '"Joseph F. Gombeda" and "Joseph Gombeda" with Army, OSS and dated earlier work; official Army entry.', note,
           "Review Box 281 for work and service dates preceding the September 1946 Army observation.", 2)
    claims.append(dict(key=P + "gombeda-identity", person_id=GOMBEDA[0], source_quality=A, claim_confidence="high", publication_status="published",
                       claim_type="identity", claim_text="A September 23, 1946 Army entry matches the Joseph F. Gombeda index filing.",
                       evidence_paraphrase="The indexed and Army names and a protected field agree. No occupational field is reproduced.",
                       identity_match_assessment=MATCH, match_notes=MATCH,
                       temporal_assessment="The recorded date is after OSS closed, so it cannot establish an earlier job or posting.",
                       sources=[ref("army", "Army entry date September 23, 1946"), ref("index", "Printed PDF p. 174 row 8, Box 281", context=True)]))

    note = ("The University of Hawaiʻi archives identify Arthur Goodfriend as a journalist, artist and Army newspaper editor. "
            "The Eisenhower Library finding aid names Army instructional-material correspondence in 1942 and 1943. Neither item supplies "
            "an OSS attachment date or the corroborating link to this uninitialed filing. Army publishing activity is not a pre-OSS civilian employer.")
    record(31, GOODFRIEND, "probable", note, "needs_identity_review",
           '"Arthur Goodfriend" with wartime OSS, Stars and Stripes, Army instructional work and 1930s art and publishing.', note +
           " Reviewed UH-Mānoa collection 247 (biographical note): https://archivesspace.library.manoa.hawaii.edu/repositories/4/resources/247 ; "
           "C. D. Jackson Papers, pre-1946 file, physical PDF p. 45: https://www.eisenhowerlibrary.gov/sites/default/files/research/finding-aids/pdf/jackson-cd-papers.pdf",
           "Compare Box 282 with earlier journal volumes and the 1942–43 correspondence for an explicit transfer or personnel crosswalk.", 3)

    return dict(bundle_version="batch-1084-page174-opening-v1", reviewer=REVIEWER, sources=sources, affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for cid in [row[4] for row in ARMY] + [GOMBEDA[1]]:
            writer.writerow(("candidate_match", cid, "accepted", MATCH, REVIEWER, "army-page174-opening-v1"))
