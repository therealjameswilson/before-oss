"""Verify the first page 195 reviews and their publication boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1105_page195_opening as opening


class Batch1105OpeningTests(unittest.TestCase):
    def test_reproducible_bundle(self):
        self.assertEqual(EvidenceBundle.model_validate(opening.build()),
                         EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))

    def test_the_firm_and_navy_have_separate_temporal_roles(self):
        bundle = EvidenceBundle.model_validate(opening.build())
        civilian, military = bundle.affiliations
        self.assertEqual((civilian.person_id, military.person_id), (opening.WHITNEY, opening.WHITNEY))
        self.assertTrue(civilian.last_civilian_pre_service)
        self.assertFalse(civilian.immediate_pre_oss)
        self.assertTrue(military.immediate_pre_oss)
        self.assertIsNone(military.employer_name_status)

    def test_oss_identity_and_unverified_leads_do_not_create_pre_oss_affiliations(self):
        bundle = EvidenceBundle.model_validate(opening.build())
        outcomes = {p.person_id: p for p in bundle.person_updates}
        self.assertEqual(outcomes[opening.HUNTINGTON].research_status, "requires_archival_review")
        candidate = next(c for c in bundle.claims if c.person_id == opening.GARRARD)
        self.assertEqual(candidate.publication_status, "withheld_low_confidence")
        self.assertNotIn("FBI", outcomes[opening.GARRARD].identity_evidence)
