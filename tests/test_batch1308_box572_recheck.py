"""Box 572 safeguards for chronology, identity and occupation categories."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1308_box572_recheck import (
    CASES, CURTIS, ERLING, IVER, JOHN, OLD, OUT, RICHARD, RODNEY, VICTOR,
)


class Box572ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {}
        for attempt in cls.bundle.research_attempts:
            _, page, _, row = attempt.key.split("-")
            cls.attempts[int(page[1:]) * 100 + int(row)] = attempt
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def test_cohort_spans_two_pages_and_preserves_prior_evidence(self):
        self.assertEqual(CASES.keys(), self.attempts.keys())
        self.assertEqual(27, len(self.people))
        self.assertEqual(17, sum(case[2] == OLD for case in CASES.values()))
        self.assertNotIn(34933, self.attempts)  # Belongs to Box 571.
        self.assertNotIn(34946, self.attempts)  # Previously reviewed Clinton L. Olson.

    def test_treasury_employment_and_commerce_credit_are_distinct(self):
        commerce, treasury = self.roles(IVER)
        self.assertEqual(("government_assignment", "1929"), (commerce.relationship_type, commerce.start_date))
        self.assertEqual(("employment", "1940"), (treasury.relationship_type, treasury.start_date))
        for role in (commerce, treasury):
            self.assertEqual(("high", "documented_prewar"), (role.claim_confidence, role.pre_oss_temporal_basis))
            self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)

    def test_roster_links_individuals_but_does_not_date_transfers(self):
        for row in (CURTIS, ERLING):
            _, _, unit = self.roles(row)
            self.assertEqual("confirmed", unit.identity_confidence)
            self.assertEqual("military_assignment", unit.relationship_type)
            self.assertEqual("99th Infantry Battalion (Separate)", unit.organization_name_as_found)
            self.assertEqual(("medium", "probable_immediate"), (unit.claim_confidence, unit.pre_oss_temporal_basis))
            self.assertIsNone(unit.start_date)
            self.assertIsNone(unit.end_date)
            self.assertTrue(unit.immediate_pre_oss)
            self.assertFalse(unit.last_civilian_pre_service)

    def test_occupation_is_not_employment_and_postwar_hits_are_not_published(self):
        for row, label in (
            (RICHARD, "Accountants and auditors"),
            (ERLING, "Asbestos and insulation workers"),
            (RODNEY, "Occupations in manufacture of radios and phonographs"),
            (CURTIS, "Farm hands, general farms"),
        ):
            occupation = self.roles(row)[1]
            self.assertTrue(occupation.role_title.startswith(label))
            self.assertIsNone(occupation.organization_key)
            self.assertEqual("unknown", occupation.relationship_type)
        self.assertEqual("1942-01-24", self.roles(RICHARD)[0].start_date)
        self.assertEqual("temporal_relation_uncertain", self.roles(RODNEY)[0].pre_oss_temporal_basis)
        self.assertFalse(self.roles(VICTOR))
        self.assertFalse(self.roles(JOHN))
        self.assertIn("Box 573", self.attempts[JOHN].rejection_reasons)
        self.assertEqual("conflicting_sources", self.people[self.attempts[JOHN].person_id].research_status)
        self.assertEqual(Counter(high=4, medium=8), Counter(c.claim_confidence for c in self.bundle.claims))
