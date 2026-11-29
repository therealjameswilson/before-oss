import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1099_page189_focused as batch


class Page189FocusedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_output_exactly_matches_the_seven_checked_rows(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(
            {int(attempt.key.rsplit("-", 1)[-1]): attempt.person_id for attempt in self.bundle.research_attempts},
            {row: data[0] for row, data in batch.COHORT.items()},
        )
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(
                [(row["target_id"], row["decision"], row["rationale"]) for row in csv.DictReader(stream)], self.decisions
            )

    def test_employment_is_distinct_from_student_and_government_roles(self):
        jobs = {aff.person_id: aff.organization_name_as_found for aff in self.bundle.affiliations if aff.relationship_type == "employment"}
        self.assertEqual(jobs, {batch.COHORT[40][0]: "Wesleyan University", batch.COHORT[45][0]: "Securities and Exchange Commission"})
        self.assertFalse(any(aff.immediate_pre_oss or aff.last_civilian_pre_service for aff in self.bundle.affiliations))
        roles = {aff.relationship_type: aff for aff in self.bundle.affiliations if aff.relationship_type != "employment"}
        self.assertEqual(set(roles), {"student", "government_assignment", "military_assignment"})
        self.assertEqual(roles["student"].organization_name_as_found, "City College of New York")
        self.assertIsNone(roles["government_assignment"].start_date)
        self.assertTrue(all(aff.claim_confidence == "medium" and aff.publication_status == "publish_qualified"
                            for aff in roles.values()))

    def test_conflicts_are_not_assigned_occupations_and_identity_is_not_a_pathway(self):
        seen = {cid: status for cid, status, _ in self.decisions}
        self.assertEqual(set(seen), {cid for ids in batch.ARMY_CANDIDATES.values() for cid in ids})
        self.assertEqual(set(seen.values()), {"conflicting"})
        no_roles = {batch.COHORT[row][0] for row in (8, 12, 35, 43)}
        self.assertTrue(no_roles.isdisjoint(aff.person_id for aff in self.bundle.affiliations))
        for row in batch.ARMY_CANDIDATES:
            person = batch.COHORT[row][0]
            claim, = [claim for claim in self.bundle.claims if claim.person_id == person]
            self.assertEqual((claim.publication_status, claim.claim_confidence), ("conflicting", "conflicting"))
