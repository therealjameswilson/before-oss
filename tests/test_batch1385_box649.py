"""Box 649: preserve employment, institutional and military distinctions."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1385_box649_closeout import (
    ARMY, CHESTER, EDGAR, EDYTHE, GLAUCIA, LATE, OUT, ROWS,
)


class Box649Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-", 1)[1]): a.person_id for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [entry for entry in getattr(self.bundle, field) if entry.person_id == self.ids[row]]

    def test_every_filing_kept_and_boundary_not_merged(self):
        self.assertEqual(set(self.ids), set(range(10, 46)))
        self.assertEqual(len(set(self.ids.values())), 36)
        self.assertIn("different surnames and boxes are preserved", ROWS[29][5])
        self.assertEqual(ROWS[32][0], "Authur P Roberta")

    def test_research_assistance_is_qualified_not_payroll(self):
        role, = self.at("affiliations", GLAUCIA)
        claim, = self.at("claims", GLAUCIA)
        self.assertEqual((role.relationship_type, role.identity_confidence, role.claim_confidence),
                         ("professional_affiliation", "probable", "medium"))
        self.assertEqual(claim.publication_status, "publish_qualified")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertIsNone(role.start_date)
        self.assertIsNone(role.end_date)
        self.assertNotEqual(role.organization_name_as_found, "Carnegie Corporation")

    def test_unlinked_candidates_including_oil_distributor_are_withheld(self):
        for row, relationship, organization in (
            (CHESTER, "student", "University of Kentucky"),
            (EDGAR, "employment", "E P Rhodes Inc"),
            (EDYTHE, "employment", "Office of Government Reports"),
        ):
            with self.subTest(row=row):
                role, = self.at("affiliations", row)
                claim, = self.at("claims", row)
                self.assertEqual(role.relationship_type, relationship)
                self.assertEqual(role.organization_name_as_found, organization)
                self.assertEqual(role.publication_status, "needs_review")
                self.assertEqual(claim.publication_status, "needs_review")

    def test_wartime_cards_give_categories_not_employers_or_immediate_sequence(self):
        for row, (_, _, label, _) in ARMY.items():
            with self.subTest(row=row):
                army, occupation = self.at("affiliations", row)
                self.assertEqual(army.identity_confidence, "confirmed")
                self.assertEqual(army.relationship_type, "military_assignment")
                self.assertEqual(army.pre_oss_temporal_basis, "temporal_relation_uncertain")
                self.assertIn(label, occupation.role_title)
                self.assertIsNone(occupation.organization_key)
                self.assertFalse(army.immediate_pre_oss or occupation.last_civilian_pre_service)

    def test_post_oss_cards_only_support_identity(self):
        for row in LATE:
            with self.subTest(row=row):
                self.assertFalse(self.at("affiliations", row))
                self.assertEqual(self.at("person_updates", row)[0].identity_status, ROWS[row][2])
