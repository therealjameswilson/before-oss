import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1086_opening_bundle as review


class Page176OpeningTest(unittest.TestCase):
    def test_wartime_cafe_not_projected_backward_and_replay(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        batch = EvidenceBundle.model_validate(raw)
        self.assertEqual(len({a.person_id for a in batch.research_attempts}), 11)
        self.assertEqual(Counter(p.research_status for p in batch.person_updates),
                         {"occupation_only_found": 10, "needs_temporal_review": 1})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in batch.affiliations))
        cafe, = [a for a in batch.affiliations if a.person_id == review.GOUBILLON]
        self.assertEqual((cafe.relationship_type, cafe.pre_oss_temporal_basis, cafe.claim_confidence, cafe.publication_status),
                         ("self_employment", "temporal_relation_uncertain", "medium", "publish_qualified"))
        self.assertIsNone(cafe.start_date)
        self.assertIsNone(cafe.end_date)
        self.assertNotIn("Café Sussex", cafe.organization_name_as_found)
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 10})
