"""Ensure the transposition and two generations are not treated as settled."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1103_amory import OUTPUT, PERSON, build


class Batch1103AmoryTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(build())

    def test_checked_in_bundle_matches_generator(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(OUTPUT.read_text(encoding="utf-8")))

    def test_name_variant_not_a_confirmed_entity_match(self):
        update, = self.bundle.person_updates
        self.assertEqual(update.person_id, PERSON)
        self.assertEqual(update.name_variants, ["Harcourt Amory, Jr."])
        self.assertEqual(update.identity_status, "probable")
        self.assertEqual(update.research_status, "needs_identity_review")
        self.assertTrue(update.manual_review_required)

    def test_a_qualified_identity_claim_does_not_publish_a_role(self):
        identity, role = self.bundle.claims
        self.assertEqual(identity.publication_status, "publish_qualified")
        self.assertEqual(identity.claim_type, "identity")
        self.assertEqual(role.publication_status, "needs_review")
        affiliate, = self.bundle.affiliations
        self.assertEqual(affiliate.relationship_type, "volunteer")
        self.assertIsNone(affiliate.employer_name_status)
        self.assertFalse(affiliate.immediate_pre_oss)
        self.assertFalse(affiliate.last_civilian_pre_service)
        self.assertEqual(affiliate.publication_status, "needs_review")
        self.assertTrue(any(s.support_type == "contradicts" for s in role.sources))
