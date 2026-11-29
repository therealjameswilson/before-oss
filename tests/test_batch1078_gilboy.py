import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1078_gilboy_bundle import OUTPUT, PERSON, build_bundle


class GilboyOpeningTest(unittest.TestCase):
    def test_earlier_harvard_and_wellesley_work_is_not_a_transfer(self):
        data = build_bundle()
        self.assertEqual(data, json.loads(OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(data)
        self.assertEqual([a.person_id for a in bundle.research_attempts], [PERSON])
        self.assertEqual({a.organization_key for a in bundle.affiliations if a.relationship_type == "employment"},
                         {"harvard", "wellesley"})
        student, = [a for a in bundle.affiliations if a.relationship_type == "student"]
        self.assertEqual((student.organization_key, student.end_date), ("barnard", "1924"))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertTrue(all(c.claim_confidence == "high" and len(c.sources) > 1 for c in bundle.claims))
