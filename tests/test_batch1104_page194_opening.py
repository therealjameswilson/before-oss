"""Keep archival locators distinct from evidence of pre-OSS work."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1104_page194_opening import HARI, HERMAN, OUTPUT, build


class Batch1104OpeningTest(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(build())

    def test_reproducible_two_first_reviews_without_affiliations(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({attempt.person_id for attempt in self.bundle.research_attempts}, {HERMAN, HARI})
        self.assertEqual(self.bundle.affiliations, [])

    def test_harjono_item_pointer_not_mistaken_for_original_review(self):
        claim = next(c for c in self.bundle.claims if c.person_id == HARI)
        self.assertEqual(claim.claim_type, "identity")
        self.assertEqual(claim.publication_status, "publish_qualified")
        research = next(p for p in self.bundle.person_updates if p.person_id == HARI)
        self.assertEqual(research.research_status, "requires_archival_review")
        self.assertIn("Box 156", research.next_action)
        self.assertIsNone(research.personnel_file_reviewed)
        self.assertIsNone(research.commissioned_officer)

    def test_older_harjes_does_not_supply_a_second_world_war_biography(self):
        claim = next(c for c in self.bundle.claims if c.person_id == HERMAN)
        self.assertEqual(claim.publication_status, "withheld_low_confidence")
        research = next(p for p in self.bundle.person_updates if p.person_id == HERMAN)
        self.assertEqual(research.identity_status, "ambiguous")
        self.assertIsNone(research.possible_duplicate_group)
