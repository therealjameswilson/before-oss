import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1078_gildee_bundle import OUTPUT, PERSON, build_bundle


class GildeeOpeningTest(unittest.TestCase):
    def test_wartime_identity_does_not_assign_an_earlier_army_post(self):
        data = build_bundle()
        self.assertEqual(data, json.loads(OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(data)
        self.assertEqual([p.person_id for p in bundle.person_updates], [PERSON])
        self.assertEqual(bundle.person_updates[0].research_status, "requires_archival_review")
        self.assertEqual(bundle.affiliations, [])
        self.assertEqual([c.claim_type for c in bundle.claims], ["identity"])
