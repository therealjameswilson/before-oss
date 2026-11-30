import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1163_page253_opening import OUT


class Page253OpeningTests(unittest.TestCase):
    def test_military_student_and_trade_evidence_have_distinct_statuses(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.assertEqual((2, 5), (len(bundle.research_attempts), len(bundle.claims)))
        immediate, = [a for a in bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual(("military_assignment", "strongly_date_bounded", "high"),
                         (immediate.relationship_type, immediate.pre_oss_temporal_basis, immediate.claim_confidence))
        self.assertFalse(any(a.relationship_type=="employment" or a.last_civilian_pre_service for a in bundle.affiliations))
        trade, = [a for a in bundle.affiliations if a.relationship_type=="unknown"]
        self.assertEqual("Paris", trade.city)
        self.assertEqual("medium", trade.claim_confidence)
        self.assertIsNone(trade.organization_key)
        latest = next(a for a in bundle.affiliations if a.pre_oss_temporal_basis=="probable_immediate")
        self.assertFalse(latest.immediate_pre_oss)
        self.assertIn("January 1944", latest.research_notes)
        self.assertIn("February", latest.research_notes)
