"""Verify Box 585 coverage and the boundaries of the new claims."""

from collections import Counter
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1321_box585_closeout import EVAN, JESSE, OUT, PARK, PARE


class Box585CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = OUT.read_text(encoding="utf-8")
        cls.bundle = EvidenceBundle.model_validate_json(cls.payload)
        cls.by_row = {int(a.key.rsplit("-", 1)[-1]): a.person_id for a in cls.bundle.research_attempts}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.by_row[row]]

    def test_all_25_rows_have_distinct_reviewed_outcomes(self):
        self.assertEqual(set(range(17, 42)), self.by_row.keys())
        self.assertEqual(25, len(set(self.by_row.values())))
        self.assertEqual(25, len(self.bundle.research_attempts))

    def test_park_preserves_bounded_army_study_and_teaching_categories(self):
        army, teacher, school = self.roles(PARK)
        self.assertEqual(("military_assignment", "1943-03-08", "high"),
                         (army.relationship_type, army.start_date, army.claim_confidence))
        self.assertEqual(("unknown", "medium", None),
                         (teacher.relationship_type, teacher.claim_confidence, teacher.organization_key))
        self.assertEqual(("student", "1940", "1942", None),
                         (school.relationship_type, school.start_date, school.end_date, school.organization_key))
        self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in self.roles(PARK)))
        changes = {r.person_id: r for r in self.bundle.person_updates}
        self.assertEqual(["Ki Buck Park"], changes[self.by_row[PARK]].name_variants)

    def test_neither_a_padded_match_nor_conflict_supplies_a_fact(self):
        for k in (PARE, JESSE, EVAN):
            self.assertFalse(self.roles(k))
        changes = {r.person_id: r for r in self.bundle.person_updates}
        self.assertEqual("conflicting", changes[self.by_row[JESSE]].identity_status)
        self.assertEqual("unresolved", changes[self.by_row[PARE]].identity_status)
        self.assertNotIn("1942-08-05", self.payload)
        self.assertNotIn("1946-04-16", self.payload)

    def test_army_field_is_category_not_civilian_employer(self):
        for k in (18, 24, 28, 32):
            military, job = self.roles(k)
            self.assertEqual(("military_assignment", "unknown"),
                             (military.relationship_type, job.relationship_type))
            self.assertIsNone(job.organization_key)
            self.assertFalse(job.last_civilian_pre_service)
        self.assertIn("Pharmacists", self.roles(32)[1].role_title)
        self.assertEqual(Counter(high=2, medium=9), Counter(c.claim_confidence for c in self.bundle.claims))

    def test_every_claim_has_resolvable_source_links(self):
        raw = json.loads(self.payload)
        source_keys = {s["key"] for s in raw["sources"]}
        for c in raw["claims"]:
            self.assertTrue(c["sources"])
            self.assertLessEqual({s["source_key"] for s in c["sources"]}, source_keys)
