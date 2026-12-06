import json
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.recover_batch1455_box719 import P


class Box719ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box719-closeout_batch-1455_2026-12-06.json"
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.rows = {a.key: a for a in cls.bundle.affiliations}

    def test_wartime_employment_is_qualified_without_dated_oss_link(self):
        miriam = self.rows[P+"14-1"]
        self.assertEqual(miriam.organization_key, P+"unrra")
        self.assertEqual(miriam.claim_confidence, "medium")
        self.assertEqual(miriam.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertFalse(miriam.immediate_pre_oss or miriam.last_civilian_pre_service)

    def test_market_is_self_employment_not_an_inferred_company(self):
        market = self.rows["sluiter-meat-market-affiliation-b884"]
        self.assertEqual(market.relationship_type, "self_employment")
        self.assertTrue(market.last_civilian_pre_service)
        self.assertIsNone(market.end_date)
        self.assertFalse(self.rows[P+"15-2"].immediate_pre_oss)
        self.assertIsNone(self.rows[P+"15-1"].organization_key)

    def test_training_and_military_card_occupations_not_promoted_to_employers(self):
        course = self.rows[P+"17-1"]
        self.assertEqual(course.relationship_type, "military_assignment")
        self.assertIsNone(course.end_date)
        self.assertFalse(course.immediate_pre_oss)
        for row in (16, 18, 19):
            civilian = self.rows[P+f"{row}-2"]
            self.assertIsNone(civilian.organization_key)
            self.assertFalse(civilian.last_civilian_pre_service)
        self.assertEqual(self.rows[P+"18-1"].claim_confidence, "medium")

    def test_all_seven_rows_have_distinct_auditable_attempts(self):
        attempts = self.bundle.research_attempts
        self.assertEqual({a.key for a in attempts}, {P+f"attempt-{r}" for r in range(13, 20)})
        self.assertEqual(len({a.person_id for a in attempts}), 7)
        self.assertTrue(all(a.outcome == "source_reviewed" and a.completed_at for a in attempts))
