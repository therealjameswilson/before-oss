"""Check the page 273 opening evidence without requiring private bulk records."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page273OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[1]/"research"
        for field in ("leontief","army"):
            p=root/f"evidence-page273-{field}_batch-1183_2026-11-30.json"
            setattr(cls,field,EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8")))

    def test_overlapping_university_and_federal_roles_are_not_a_single_transfer(self):
        jobs=[a for a in self.leontief.affiliations if a.relationship_type=="employment"]
        self.assertEqual(len(jobs),4)
        self.assertTrue(all(a.employer_name_status=="named" and a.claim_confidence=="high" for a in jobs))
        self.assertTrue(all(not a.last_civilian_pre_service and not a.immediate_pre_oss for a in jobs))
        bls,=[a for a in jobs if a.organization_name_as_found=="Bureau of Labor Statistics"]
        self.assertEqual(bls.start_date,"1941")
        harvard,=[a for a in jobs if a.organization_name_as_found=="Harvard University"]
        self.assertIsNone(harvard.start_date)
        self.assertIn("1932 and 1933",harvard.research_notes)
        ministry,=[a for a in self.leontief.affiliations if a.relationship_type=="government_assignment"]
        self.assertIsNone(ministry.employer_name_status)

    def test_duplicate_edward_leon_receives_no_transfer_or_work_claim(self):
        edward,=[a for a in self.army.research_attempts if a.key.endswith("-attempt-4")]
        decision,=[u for u in self.army.person_updates if u.person_id==edward.person_id]
        self.assertEqual(decision.research_status,"needs_identity_review")
        self.assertIn("ten literal Army candidates",edward.rejection_reasons)
        self.assertTrue(all(c.person_id!=edward.person_id for c in self.army.claims))
        category,=self.army.affiliations
        self.assertIsNone(category.organization_key)
        self.assertEqual(category.claim_confidence,"medium")
        self.assertEqual(category.role_title,"Post-office clerk (Army civilian category)")
