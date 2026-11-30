import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1162_page252_klay import OUT as KLAY
from scripts.generate_batch1162_page252_klieforth import OUT as KLIEFORTH


class Page252OpeningTests(unittest.TestCase):
    def test_klieforth_diplomatic_positions_and_student_roles(self):
        bundle = EvidenceBundle.model_validate_json(KLIEFORTH.read_text(encoding="utf-8"))
        by_city = {a.city: a for a in bundle.affiliations if a.relationship_type=="government_assignment"}
        self.assertEqual({"Cali","Bogotá"}, set(by_city))
        self.assertEqual(("1942","1943"),(by_city["Cali"].start_date,by_city["Cali"].end_date))
        self.assertEqual(2,sum(a.relationship_type=="student" for a in bundle.affiliations))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertEqual("unknown",next(a.relationship_type for a in bundle.affiliations if a.role_title=="General office clerk"))

    def test_klay_period_masthead_and_uncertain_press_employer(self):
        bundle = EvidenceBundle.model_validate_json(KLAY.read_text(encoding="utf-8"))
        news, press = [a for a in bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual(("Szabadság","1935","1941","high"),
                         (news.organization_name_as_found,news.start_date,news.end_date,news.claim_confidence))
        self.assertEqual(("Consolidated Press","medium","publish_qualified"),
                         (press.organization_name_as_found,press.claim_confidence,press.publication_status))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertFalse(any("Népszava" in name for org in bundle.organizations for name in org.aliases))
