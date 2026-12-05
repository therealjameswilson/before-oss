"""Regression checks for Box 652's date disagreements and unmatched candidates."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1388_box652_closeout import (
    ALFRED, ANTHONY, ARMY, BEFORE_OSS, HENSON, OUT, RAYMOND, ROBERT, VINCENT,
)


class Box652Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {
            int(attempt.key.rsplit("-", 1)[1]): attempt.person_id
            for attempt in cls.bundle.research_attempts
        }

    def at(self, field, row):
        return [record for record in getattr(self.bundle, field) if record.person_id == self.ids[row]]

    def test_complete_box_with_two_unbridged_french_candidates(self):
        self.assertEqual(set(self.ids), set(range(3, 33)))
        self.assertEqual(len(set(self.ids.values())), 30)
        for row in (ALFRED, ROBERT):
            with self.subTest(row=row):
                update, = self.at("person_updates", row)
                self.assertEqual(update.research_status, "needs_identity_review")
                self.assertFalse(self.at("affiliations", row))
                self.assertFalse(self.at("claims", row))

    def test_disputed_dates_do_not_become_an_exact_transfer(self):
        broadcast, study = self.at("affiliations", RAYMOND)
        self.assertEqual(broadcast.relationship_type, "government_assignment")
        self.assertEqual(broadcast.pre_oss_temporal_basis, "probable_immediate")
        self.assertEqual((broadcast.start_date, broadcast.end_date), ("1942", None))
        self.assertFalse(broadcast.immediate_pre_oss)
        for date in ("April 1942", "3 May 1942", "September 1943", "April 1944"):
            self.assertIn(date, broadcast.research_notes)
        self.assertEqual(study.relationship_type, "student")
        self.assertIn("not that a doctorate was awarded", study.research_notes)
        self.assertFalse(study.last_civilian_pre_service)

    def test_field_artillery_is_not_an_oss_department(self):
        army, = self.at("affiliations", HENSON)
        self.assertEqual(army.organization_name_as_found, "U.S. Army Field Artillery")
        self.assertEqual(army.claim_confidence, "high")
        self.assertFalse(army.immediate_pre_oss)
        self.assertEqual((army.start_date, army.end_date), (None, None))
        self.assertEqual(
            {claim.claim_type for claim in self.at("claims", HENSON)},
            {"identity", "other_pre_oss_affiliation"},
        )

    def test_army_observations_respect_foundation_and_do_not_name_employers(self):
        for row in ARMY:
            with self.subTest(row=row):
                army, *categories = self.at("affiliations", row)
                self.assertEqual(army.claim_confidence, "high" if row in BEFORE_OSS else "medium")
                self.assertFalse(army.immediate_pre_oss)
                self.assertFalse(army.last_civilian_pre_service)
                for category in categories:
                    self.assertIsNone(category.organization_key)
                    self.assertIsNone(category.organization_name_as_found)
                    self.assertFalse(category.last_civilian_pre_service)
        _, minerals = self.at("affiliations", 15)
        self.assertIn("minerals", minerals.role_title)
        self.assertNotIn("petroleum", minerals.role_title.lower())
        _, student = self.at("affiliations", 14)
        self.assertEqual(student.relationship_type, "student")
        _, sales = self.at("affiliations", VINCENT)
        self.assertIn("Salespersons", sales.role_title)

    def test_retains_variant_without_merging_rocca_and_rocco(self):
        update, = self.at("person_updates", ANTHONY)
        self.assertIn("Anthony A Rocca", update.name_variants)
        self.assertNotEqual(self.ids[ANTHONY], self.ids[RAYMOND])
        self.assertNotEqual(self.ids[ANTHONY], self.ids[VINCENT])
