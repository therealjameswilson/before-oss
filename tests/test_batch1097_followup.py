import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1097_page187_followup as batch


class Page187FollowupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(batch.build_bundle())

    def test_reproducible_evidence_and_checked_decisions(self):
        self.assertEqual(batch.build_bundle(), json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({review.person_id for review in self.bundle.research_attempts}, {person[0] for person in batch.PEOPLE.values()})
        self.assertEqual(len(self.bundle.research_attempts), 7)
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual([(row["target_id"], row["decision"]) for row in decisions], [(target, decision) for target, decision, _ in batch.CANDIDATES])
        self.assertEqual(sum(row["decision"] == "conflicting" for row in decisions), 2)

    def test_hadary_pathway_last_civilian_employer_and_earlier_work_are_distinct(self):
        army, usda, council = (next(aff for aff in self.bundle.affiliations if aff.key == batch.P + f"hadary-{suffix}") for suffix in ("army", "usda", "council"))
        self.assertEqual((army.relationship_type, army.immediate_pre_oss, army.last_civilian_pre_service, army.start_date), ("military_assignment", True, False, "1944-11"))
        self.assertEqual((usda.relationship_type, usda.immediate_pre_oss, usda.last_civilian_pre_service, usda.start_date, usda.end_date), ("employment", False, True, "1943-06", "1944-11"))
        self.assertEqual((council.relationship_type, council.immediate_pre_oss, council.last_civilian_pre_service), ("professional_affiliation", False, False))
        self.assertTrue(all(claim.sources for claim in self.bundle.claims if claim.person_id == batch.PEOPLE[10][0]))

    def test_protected_matches_and_namesake_clues_do_not_confer_employers(self):
        for row in (2, 16, 44):
            with self.subTest(row=row):
                self.assertFalse(any(aff.person_id == batch.PEOPLE[row][0] for aff in self.bundle.affiliations))
        for row in (32, 37, 41):
            with self.subTest(row=row):
                aff = next(aff for aff in self.bundle.affiliations if aff.person_id == batch.PEOPLE[row][0])
                self.assertEqual((aff.relationship_type, aff.organization_key, aff.employer_name_status), ("unknown", None, None))
                self.assertEqual(aff.publication_status, "publish_qualified")
