"""Validate the page 196 reviewed cohort and auxiliary extension."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1106_page196_army as army


class Page196ArmyTests(unittest.TestCase):
    def setUp(self):
        data, self.decisions = army.build()
        self.bundle = EvidenceBundle.model_validate(data)

    def test_bundle_has_distinct_first_attempts_and_explicit_sources(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(army.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len(self.bundle.person_updates), 25)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 25)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        self.assertEqual(len(self.decisions), 17)
        for claim in self.bundle.claims:
            keys = [citation.source_key for citation in claim.sources]
            self.assertEqual(len(keys), len(set(keys)))

    def test_harvard_was_employer_but_coi_transfer_is_not_inferred(self):
        named_verified = [a for a in self.bundle.affiliations
                          if a.employer_name_status == "named" and a.claim_confidence == "high"]
        self.assertEqual([a.organization_name_as_found for a in named_verified], ["Harvard University"])
        [coi] = [a for a in self.bundle.affiliations if a.key.endswith("-hartshorne-coi")]
        self.assertEqual(coi.relationship_type, "government_assignment")
        self.assertFalse(coi.immediate_pre_oss)
        self.assertFalse(coi.last_civilian_pre_service)

    def test_aircraft_rows_are_not_automobile_employers_or_the_pilot(self):
        by_key = {a.key: a for a in self.bundle.affiliations}
        for row in (25, 26):
            observation = by_key[army.P + f"occupation-{row}"]
            self.assertIn("Aircraft manufacturing", observation.occupation)
            self.assertIsNone(observation.organization_key)
            self.assertEqual(observation.pre_oss_temporal_basis, "temporal_relation_uncertain")
            self.assertNotEqual(observation.person_id, by_key[army.P + "hartmeister-aaf"].person_id)
        immediate = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual({a.key for a in immediate}, {army.P + "harrow-army", army.P + "hartmeister-aaf"})
        self.assertTrue(all(a.relationship_type == "military_assignment" for a in immediate))

    def test_waac_clerical_student_and_shared_cases_remain_separate(self):
        data = {a.key: a for a in self.bundle.affiliations}
        self.assertEqual(data[army.P + "waac-202-15-civilian"].occupation, "Stenography or typing")
        student = data[army.P + "waac-228-19-civilian"]
        self.assertEqual(student.relationship_type, "student")
        self.assertIsNone(student.organization_key)
        self.assertIsNone(student.employer_name_status)
        self.assertFalse(student.immediate_pre_oss)
        held = next(c for c in self.bundle.claims if c.key.endswith("held-198-45-claim"))
        self.assertEqual(held.publication_status, "withheld_low_confidence")
        self.assertFalse(any(a.person_id == held.person_id for a in self.bundle.affiliations))
