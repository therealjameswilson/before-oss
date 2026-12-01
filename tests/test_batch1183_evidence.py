"""Check the page 273 evidence without requiring private bulk records."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page273OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[1]/"research"
        for field in ("leontief","army","closeout"):
            p=root/f"evidence-page273-{field}_batch-1183_2026-11-30.json"
            setattr(cls,field,EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8")))
        p=root/"evidence-page273-lepage_batch-1183_2026-12-01.json"
        cls.lepage=EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8"))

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

    def test_all_individual_first_reviews_preserve_originals(self):
        attempts=self.leontief.research_attempts + self.army.research_attempts + self.closeout.research_attempts
        self.assertEqual(len(attempts),46)
        self.assertEqual(len({a.person_id for a in attempts}),46)
        self.assertTrue(all(a.attempt_number==1 for a in attempts))
        for row in (3,5,6,16,17,36,37):
            a,=[a for a in self.closeout.research_attempts if a.key.endswith(f"-attempt-{row}")]
            self.assertFalse(any(c.person_id==a.person_id for c in self.closeout.claims))

    def test_leong_research_is_qualified_and_a_byline_is_not_payroll(self):
        a,=[a for a in self.closeout.research_attempts if a.key.endswith("-attempt-28")]
        roles=[f for f in self.closeout.affiliations if f.person_id==a.person_id]
        self.assertEqual(len(roles),3)
        self.assertTrue(all(f.identity_confidence=="probable" and f.publication_status=="publish_qualified" for f in roles))
        byline,=[f for f in roles if f.relationship_type=="professional_affiliation"]
        self.assertIsNone(byline.employer_name_status)
        self.assertTrue(all(not f.immediate_pre_oss and not f.last_civilian_pre_service for f in roles))
        for row in (22,27,40):
            b,=[b for b in self.closeout.research_attempts if b.key.endswith(f"-attempt-{row}")]
            self.assertFalse(any(f.person_id==b.person_id for f in self.closeout.affiliations))

    def test_only_the_corroborated_lepage_receives_the_ships_employer_and_transfer(self):
        follow,=self.lepage.research_attempts
        later,=[a for a in self.closeout.research_attempts if a.key.endswith("-attempt-37")]
        earlier,=[a for a in self.closeout.research_attempts if a.key.endswith("-attempt-36")]
        self.assertEqual((follow.person_id,follow.attempt_number),(later.person_id,2))
        self.assertNotEqual(follow.person_id,earlier.person_id)
        job,=[a for a in self.lepage.affiliations if a.relationship_type=="employment"]
        self.assertEqual(job.organization_name_as_found,"Compagnie Générale Transatlantique")
        self.assertFalse(job.last_civilian_pre_service)
        posting,=[a for a in self.lepage.affiliations if a.immediate_pre_oss]
        self.assertEqual((posting.relationship_type,posting.end_date),("military_assignment","1943-05-24"))
        self.assertTrue(all(a.person_id==later.person_id for a in self.lepage.affiliations))
