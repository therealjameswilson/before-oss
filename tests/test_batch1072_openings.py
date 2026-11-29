import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1072_garvan_bundle import OUTPUT as GARVAN_OUTPUT, build_bundle as garvan_bundle
from scripts.generate_batch1072_opening_bundle import OUTPUT as GARNONS_OUTPUT, build_bundle as garnons_bundle


class Page162OpeningsTest(unittest.TestCase):
    def test_garnons_clipped_index_is_distinct_from_his_documented_name_and_branch(self):
        raw = garnons_bundle()
        self.assertEqual(raw, json.loads(GARNONS_OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        self.assertIn("Garnons-Willia", bundle.sources[0].locator)
        self.assertEqual(bundle.person_updates[0].personnel_category, "commissioned_naval_officer")
        self.assertTrue(bundle.person_updates[0].allied_or_foreign_personnel)
        self.assertEqual(bundle.affiliations[0].relationship_type, "military_assignment")
        self.assertFalse(bundle.affiliations[0].immediate_pre_oss)
        self.assertFalse(bundle.affiliations[0].last_civilian_pre_service)

    def test_garvan_earlier_yale_is_education_not_the_assigned_wartime_role(self):
        raw = garvan_bundle()
        self.assertEqual(raw, json.loads(GARVAN_OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual(bundle.affiliations[0].relationship_type, "student")
        self.assertFalse(bundle.affiliations[0].immediate_pre_oss)
        self.assertFalse(bundle.affiliations[0].last_civilian_pre_service)
        self.assertIn("1942", bundle.affiliations[0].date_precision)
        self.assertIn("OSS", bundle.claims[0].temporal_assessment)
