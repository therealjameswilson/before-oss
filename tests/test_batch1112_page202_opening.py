"""Check the evidence boundaries on the first two page 202 reviews."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1112_page202_opening as opening


class Page202OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_first_reviews_for_two_people_replay_exactly(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({opening.HELBERG, opening.HELLMAN}, {a.person_id for a in self.bundle.research_attempts})
        self.assertEqual([1, 1], [a.attempt_number for a in self.bundle.research_attempts])

    def test_earlier_employment_is_not_an_immediate_transfer(self):
        self.assertEqual(4, len(self.bundle.affiliations))
        for aff in self.bundle.affiliations:
            with self.subTest(organization=aff.organization_name_as_found):
                self.assertEqual(("employment", "documented_prewar"), (aff.relationship_type, aff.pre_oss_temporal_basis))
                self.assertFalse(aff.immediate_pre_oss or aff.last_civilian_pre_service)
        life = next(a for a in self.bundle.affiliations if a.organization_name_as_found == "Life Magazine")
        self.assertEqual(("1936", "1938", "high"), (life.start_date, life.end_date, life.claim_confidence))

    def test_geilo_is_qualified_and_helberg_is_not_labeled_us_army(self):
        hotel = next(a for a in self.bundle.affiliations if a.organization_name_as_found == "Geilo Hotel")
        self.assertEqual(("medium", "publish_qualified", None),
                         (hotel.claim_confidence, hotel.publication_status, hotel.role_title))
        helberg = next(p for p in self.bundle.person_updates if p.person_id == opening.HELBERG)
        self.assertEqual("foreign_or_allied_military_personnel", helberg.personnel_category)
        self.assertIn("commissioned_officer", helberg.model_fields_set)
        self.assertIsNone(helberg.commissioned_officer)
        self.assertTrue(helberg.allied_or_foreign_personnel)
