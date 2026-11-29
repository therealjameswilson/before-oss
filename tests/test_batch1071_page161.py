import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1071_page161_bundle import DECISIONS, OUTPUT, ROWS, build_bundle


class Page161Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_exactly_one_first_attempt_per_new_profile(self):
        self.assertEqual(len(self.bundle.research_attempts), 44)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts},
                         {person_id for person_id, _, _ in ROWS.values()})
        self.assertFalse({24, 30} & ROWS.keys())

    def test_earlier_military_and_academic_roles_do_not_assert_employment(self):
        galun = next(a for a in self.bundle.affiliations if a.person_id == ROWS[14][0])
        garbuny = next(a for a in self.bundle.affiliations if a.person_id == ROWS[38][0])
        self.assertEqual((galun.relationship_type, galun.immediate_pre_oss),
                         ("military_assignment", True))
        self.assertEqual((garbuny.relationship_type, garbuny.immediate_pre_oss),
                         ("professional_affiliation", False))
        self.assertFalse(any(a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_conflicts_preserve_original_names_and_do_not_inherit_army_occupations(self):
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            verdicts = list(csv.DictReader(handle))
        self.assertEqual(len(verdicts), 12)
        self.assertEqual(sum(row["decision"] == "conflicting" for row in verdicts), 3)
        self.assertEqual(sum(row["decision"] == "plausible" for row in verdicts), 2)
        excluded = {ROWS[row][0] for row in (1, 3, 4, 5, 7, 26, 27)}
        self.assertTrue(excluded.isdisjoint(a.person_id for a in self.bundle.affiliations))
