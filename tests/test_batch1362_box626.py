"""Evidence-preservation checks for the two Box 626 page regions."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1362_box626_closeout import CASES, EDWARD, EDWIN, LAW, PUSEY, PUSKAS, PYLE, PYTLINSKI


class Box626Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box626-closeout_batch-1362_2026-12-05.json"
        cls.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))

    def person_at(self, row):
        return next(
            item.person_id for item in self.bundle.research_attempts
            if item.key.endswith(f"-{row//100}-attempt-{row%100}")
        )

    def affiliations_at(self, row):
        return [entry for entry in self.bundle.affiliations if entry.person_id == self.person_at(row)]

    def test_cohort_uses_both_printed_page_regions(self):
        self.assertEqual(set(CASES), set(range(38031, 38047)) | set(range(38101, 38108)))
        self.assertEqual(len(self.bundle.research_attempts), 23)
        self.assertEqual({self.person_at(r) for r in CASES}, {u.person_id for u in self.bundle.person_updates})

    def test_putzell_firm_and_coi_are_distinct_and_edward_inherits_neither(self):
        self.assertNotEqual(self.person_at(EDWIN), self.person_at(EDWARD))
        self.assertFalse(self.affiliations_at(EDWARD))
        roles = self.affiliations_at(EDWIN)
        law = next(a for a in roles if a.key == LAW)
        self.assertEqual((law.start_date, law.end_date), ("1937", None))
        self.assertFalse(law.immediate_pre_oss)
        self.assertTrue(law.last_civilian_pre_service)
        immediate, = [a for a in roles if a.immediate_pre_oss]
        self.assertEqual(immediate.relationship_type, "government_assignment")
        self.assertEqual(immediate.pre_oss_temporal_basis, "probable_immediate")
        self.assertEqual(immediate.claim_confidence, "medium")
        student, = [a for a in roles if a.relationship_type == "student"]
        self.assertEqual(student.organization_name_as_found, "Harvard Law School")
        obsolete = next(c for c in self.bundle.claims if c.key == "edwin-putzell-immediate-affiliation-b781")
        self.assertEqual(obsolete.publication_status, "rejected")

    def test_tentative_identity_leads_do_not_become_affiliations(self):
        for row in (PUSEY, PYLE):
            with self.subTest(row=row):
                self.assertFalse(self.affiliations_at(row))
                lead, = [c for c in self.bundle.claims if c.person_id == self.person_at(row)]
                self.assertEqual(lead.publication_status, "withheld_low_confidence")

    def test_exact_army_roles_do_not_assign_an_employer_or_immediate_transfer(self):
        for row, day, grade in ((PUSKAS, "1944-03-03", "medium"), (PYTLINSKI, "1941-06-20", "high")):
            with self.subTest(row=row):
                military, = [a for a in self.affiliations_at(row) if a.relationship_type == "military_assignment"]
                occupation, = [a for a in self.affiliations_at(row) if a.relationship_type == "unknown"]
                self.assertEqual((military.start_date, military.claim_confidence), (day, grade))
                self.assertFalse(military.immediate_pre_oss)
                self.assertIsNone(occupation.organization_key)
