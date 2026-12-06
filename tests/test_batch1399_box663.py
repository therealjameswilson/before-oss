"""Guard the Box 663 evidence distinctions on both printed pages."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1399_box663_closeout import (
    CARDS, GROUP_PEERS, LELAND, MARCELLO, MISMATCHES, OUT, ROBERT, ROWS, THEODORE,
)


class Box663Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {tuple(map(int, a.key.split("-")[-2:])): a.person_id
                   for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [item for item in getattr(self.bundle, field) if item.person_id == self.ids[row]]

    def test_all_27_rows_are_reviewed_without_resolving_either_shared_field(self):
        self.assertEqual(set(self.ids), set(ROWS))
        self.assertEqual(len(set(self.ids.values())), 27)
        self.assertEqual(len(self.bundle.research_attempts), 27)
        self.assertEqual(len({a.key for a in self.bundle.affiliations}), len(self.bundle.affiliations))
        for row in GROUP_PEERS:
            update, = self.at("person_updates", row)
            self.assertTrue(update.manual_review_required)
            self.assertEqual(update.identity_status, "conflicting")
            self.assertEqual(self.at("affiliations", row), [])
        for row in MISMATCHES:
            self.assertEqual(self.at("affiliations", row), [])
            claim, = self.at("claims", row)
            self.assertEqual(claim.publication_status, "conflicting")

    def test_exact_army_cards_name_no_employer_and_reserve_entry_is_not_activation(self):
        for row in CARDS:
            army, category = self.at("affiliations", row)
            self.assertEqual(army.relationship_type, "military_assignment")
            self.assertFalse(army.immediate_pre_oss)
            self.assertFalse(category.last_civilian_pre_service)
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.employer_name_status)
        reserve, student = self.at("affiliations", MARCELLO)
        self.assertEqual((reserve.role_title, reserve.start_date), ("Enlisted Reserve Corps entry", "1942-09-14"))
        self.assertIn("not activation", reserve.research_notes)
        self.assertEqual(student.relationship_type, "student")

    def test_rovzar_chronology_qualified_without_deleting_reported_service(self):
        school, airborne = self.at("affiliations", ROBERT)
        self.assertEqual(school.city, "Mexico City")
        self.assertIsNone(airborne.start_date)
        self.assertFalse(airborne.immediate_pre_oss)
        self.assertEqual(airborne.publication_status, "publish_qualified")
        conflict, = [c for c in self.at("claims", ROBERT) if c.publication_status == "conflicting"]
        self.assertEqual(conflict.affiliation_key, airborne.key)
        self.assertTrue(any(c.support_type == "contradicts" for c in conflict.sources))

    def test_rousseau_and_rounds_keep_education_and_assignments_separate(self):
        roles = self.at("affiliations", THEODORE)
        self.assertEqual(sum(r.relationship_type == "student" for r in roles), 3)
        last, = [r for r in roles if r.last_civilian_pre_service]
        self.assertEqual(last.relationship_type, "employment")
        military, = [r for r in roles if r.immediate_pre_oss]
        self.assertEqual((military.relationship_type, military.claim_confidence), ("military_assignment", "medium"))
        flyer, london, consular = self.at("affiliations", LELAND)
        self.assertEqual(flyer.role_title, "Volunteer flyer")
        self.assertEqual(london.city, "London")
        self.assertNotEqual(london.organization_key, consular.organization_key)
        self.assertEqual(london.pre_oss_temporal_basis, "temporal_relation_uncertain")
