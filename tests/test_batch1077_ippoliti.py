import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1077_ippoliti_bundle import OUTPUT, PERSON, build_bundle


class IppolitiBoardTest(unittest.TestCase):
    def test_exact_board_crosswalk_does_not_name_a_civilian_employer(self):
        data = build_bundle()
        self.assertEqual(data, json.loads(OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(data)
        post, = bundle.affiliations
        self.assertEqual((post.person_id, post.relationship_type), (PERSON, "military_assignment"))
        self.assertTrue(post.immediate_pre_oss)
        self.assertFalse(post.last_civilian_pre_service)
        self.assertIsNone(post.employer_name_status)
        self.assertEqual(bundle.person_updates[0].research_status, "requires_archival_review")
