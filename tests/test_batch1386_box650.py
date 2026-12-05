"""Regression checks for a two-page box and overlapping person names."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1386_box650_closeout import (
    ARMY, ARTHUR_C, BOUNDARY, HENRY_L, MARCUS, OUT, WALTER, WILLIAM_ARMY, WILLIAM_NAVY,
)


class Box650Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-", 1)[1]): a.person_id for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [entry for entry in getattr(self.bundle, field) if entry.person_id == self.ids[row]]

    def test_two_page_filing_scope_and_unmerged_identifiers(self):
        self.assertEqual(set(self.ids), {BOUNDARY, *range(1, 28)})
        self.assertEqual(len(set(self.ids.values())), 28)
        self.assertNotEqual(self.ids[WILLIAM_ARMY], self.ids[WILLIAM_NAVY])
        self.assertNotEqual(self.ids[4], self.ids[6])
        self.assertFalse(self.at("affiliations", WILLIAM_NAVY))
        self.assertFalse(self.at("affiliations", BOUNDARY))

    def test_no_conflation_of_researcher_and_two_naval_candidates(self):
        study, = self.at("affiliations", HENRY_L)
        claim, = self.at("claims", HENRY_L)
        self.assertEqual(study.relationship_type, "student")
        self.assertEqual((study.identity_confidence, claim.publication_status), ("probable", "publish_qualified"))
        self.assertFalse(study.immediate_pre_oss or study.last_civilian_pre_service)
        self.assertTrue(any(s.source_key.endswith("navy1944") and s.support_type == "context_only"
                            for s in claim.sources))
        self.assertFalse(self.at("affiliations", WALTER))

    def test_automobile_label_and_reserve_entry_are_precise(self):
        army, occupation = self.at("affiliations", 1)
        self.assertEqual((army.role_title, army.start_date), ("Army Enlisted Reserve Corps entry", "1942-07-20"))
        self.assertIn("automobiles", occupation.role_title)
        self.assertNotIn("aircraft", occupation.role_title)
        self.assertIsNone(occupation.organization_key)
        self.assertFalse(army.immediate_pre_oss)

    def test_card_dates_follow_oss_foundation_policy(self):
        for row in ARMY:
            army, occupation = self.at("affiliations", row)
            with self.subTest(row=row):
                self.assertFalse(army.immediate_pre_oss or occupation.last_civilian_pre_service)
                self.assertIsNone(occupation.organization_key)
                if row == MARCUS:
                    self.assertEqual((army.start_date, army.pre_oss_temporal_basis, army.claim_confidence),
                                     ("1941-02-03", "documented_prewar", "high"))
                else:
                    self.assertEqual(army.pre_oss_temporal_basis, "temporal_relation_uncertain")

    def test_arthur_c_gets_no_details_from_conflicting_card(self):
        self.assertFalse(self.at("affiliations", ARTHUR_C))
        update, = self.at("person_updates", ARTHUR_C)
        self.assertEqual((update.identity_status, update.research_status), ("conflicting", "conflicting_sources"))
