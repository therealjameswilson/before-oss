"""The shipboard work of one person cannot be assigned to a colleague."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page274OpeningTests(unittest.TestCase):
    def test_only_corroborated_lesout_gets_the_qualified_report(self):
        p=Path(__file__).resolve().parents[1]/"research/evidence-page274-lesout_batch-1184_2026-12-01.json"
        bundle=EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8"))
        assessment={u.research_status:u for u in bundle.person_updates}
        self.assertEqual(set(assessment),{"needs_identity_review","needs_temporal_review"})
        role,=bundle.affiliations
        self.assertEqual(role.person_id,assessment["needs_temporal_review"].person_id)
        self.assertNotEqual(role.person_id,assessment["needs_identity_review"].person_id)
        self.assertIsNone(role.start_date)
        self.assertIsNone(role.end_date)
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertEqual((role.claim_confidence,role.publication_status),("medium","publish_qualified"))
        self.assertNotIn("cook",role.role_title.lower())
        self.assertEqual(len(bundle.research_attempts),2)
