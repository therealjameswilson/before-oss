import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1165_page255_opening import OUT


class Page255OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_earlier_mgm_work_and_last_civilian_hotel_are_distinct(self):
        affiliations = self.bundle.affiliations
        hotel, = [a for a in affiliations if a.last_civilian_pre_service]
        self.assertEqual(("Kuta Beach Hotel", "self_employment"),
                         (hotel.organization_name_as_found, hotel.relationship_type))
        named, = [a for a in affiliations if a.employer_name_status == "named"]
        self.assertEqual(("MGM", "employment"), (named.organization_name_as_found, named.relationship_type))
        self.assertFalse(any(a.immediate_pre_oss for a in affiliations))

    def test_trained_military_role_is_qualified_and_education_not_employment(self):
        affiliations = self.bundle.affiliations
        school, = [a for a in affiliations if a.relationship_type == "student"]
        self.assertEqual("UCLA", school.organization_name_as_found)
        military, = [a for a in affiliations if a.relationship_type == "military_assignment"]
        self.assertEqual(("medium", "publish_qualified", "temporal_relation_uncertain"),
                         (military.claim_confidence, military.publication_status, military.pre_oss_temporal_basis))
        self.assertEqual((4, 1), (len(self.bundle.claims), len(self.bundle.research_attempts)))
