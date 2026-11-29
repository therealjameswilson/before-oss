import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1068_opening_bundle import OUTPUT, PERSON, build_bundle


class Batch1068OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_owi_is_the_only_immediate_employer_and_not_a_military_assignment(self):
        owi, doho, union = self.bundle.affiliations
        self.assertEqual(owi.person_id, PERSON)
        self.assertEqual(owi.relationship_type, "employment")
        self.assertEqual(owi.pre_oss_temporal_basis, "explicit_immediate")
        self.assertTrue(owi.immediate_pre_oss)
        self.assertTrue(all(not a.last_civilian_pre_service for a in self.bundle.affiliations))
        for item in (doho, union):
            self.assertFalse(item.immediate_pre_oss)
            self.assertEqual(item.relationship_type, "professional_affiliation")
        self.assertEqual(union.publication_status, "publish_qualified")

    def test_wartime_order_corroborates_identity_not_owi_dates(self):
        owi = next(c for c in self.bundle.claims if c.claim_type == "immediate_pre_oss_affiliation")
        order = next(s for s in owi.sources if s.source_key.endswith("-order"))
        self.assertEqual(order.support_type, "context_only")
        (update,) = self.bundle.person_updates
        self.assertEqual(update.person_id, PERSON)
        self.assertFalse(update.commissioned_officer)
        self.assertEqual(update.research_status, "verified_employer_found")
