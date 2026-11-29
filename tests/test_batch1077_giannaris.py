import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1077_giannaris_bundle import OUTPUT, PERSON, build_bundle


class GiannarisOpeningTest(unittest.TestCase):
    def test_board_separates_civilian_work_from_army_assignment(self):
        data = build_bundle()
        self.assertEqual(data, json.loads(OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(data)
        self.assertEqual([a.person_id for a in bundle.research_attempts], [PERSON])
        job, = [a for a in bundle.affiliations if a.relationship_type == "employment"]
        army, = [a for a in bundle.affiliations if a.relationship_type == "military_assignment"]
        self.assertEqual(job.organization_name_as_found, "Montgomery Ward")
        self.assertIsNone(job.role_title)
        self.assertFalse(job.immediate_pre_oss or job.last_civilian_pre_service)
        self.assertTrue(army.immediate_pre_oss)
        self.assertTrue(all(c.claim_confidence == "confirmed" and c.sources for c in bundle.claims))
