"""Verify page 203 first-review closure and keep wartime context out of employer totals."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1113_page203_army as army
from scripts import generate_batch1113_page203_closing as closing
from scripts import generate_batch1113_page203_opening as opening


class Page203ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_replay_and_nonoverlapping_first_reviews(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        bundles = [self.bundle, EvidenceBundle.model_validate(army.build()[0]), EvidenceBundle.model_validate(opening.build())]
        ids = [a.person_id for b in bundles for a in b.research_attempts]
        self.assertEqual(24, len(self.bundle.research_attempts))
        self.assertEqual((46, 46), (len(ids), len(set(ids))))
        self.assertTrue(all(a.attempt_number == 1 for b in bundles for a in b.research_attempts))

    def test_hengshoon_keeps_citations_and_does_not_promote_unsequenced_work(self):
        identity, other = [c for c in self.bundle.claims if c.person_id == closing.HENG]
        self.assertEqual(("identity", "high", "published"),
                         (identity.claim_type, identity.claim_confidence, identity.publication_status))
        self.assertTrue({closing.P+"uk", closing.P+"cia"}.issubset({s.source_key for s in identity.sources}))
        self.assertEqual("medium", other.claim_confidence)
        context, = self.bundle.affiliations
        self.assertEqual(("unknown", "temporal_relation_uncertain", "publish_qualified"),
                         (context.relationship_type, context.pre_oss_temporal_basis, context.publication_status))
        self.assertIsNone(context.organization_key)
        self.assertFalse(context.immediate_pre_oss or context.last_civilian_pre_service)

    def test_same_name_alternatives_stay_unresolved(self):
        review = {p.person_id: p for p in self.bundle.person_updates}
        for row in (14, 15, 26, 27):
            claim = next(c for c in self.bundle.claims if c.key.endswith(f"{row}-identity"))
            self.assertEqual("ambiguous", review[claim.person_id].identity_status)
            self.assertIsNone(claim.affiliation_key)
        self.assertTrue(all(c.affiliation_key is None for c in self.bundle.claims if c.person_id != closing.HENG))
