import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1100_page190_focused as batch


class Page190FocusedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_exact_cohort_and_one_documented_alias_link(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        by_row = {int(a.key.rsplit("-", 1)[-1]): a for a in self.bundle.research_attempts}
        self.assertEqual(set(by_row), {4, 5, 8, 9, 11, 16, 17, 18, 19, 20, 22, 24, 25, 26, 27, 30, 37, 39, 40})
        self.assertEqual(by_row[39].person_id, batch.HAYDEN)
        self.assertEqual(by_row[39].attempt_number, 2)
        self.assertEqual(
            [(target, decision) for kind, target, decision, _ in self.decisions if kind == "person_entity"],
            [(batch.HAMILTON_ALIAS, "merge_into:" + batch.HAYDEN)],
        )
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(
                self.decisions, [(r["target_type"], r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)]
            )

    def test_studio_army_students_and_unresolved_names_are_separate(self):
        affiliations = self.bundle.affiliations
        jobs = [a for a in affiliations if a.relationship_type == "employment"]
        self.assertEqual([(a.person_id, a.organization_name_as_found) for a in jobs], [(batch.HAYDEN, "Paramount Pictures")])
        self.assertFalse(any(a.last_civilian_pre_service for a in affiliations))
        self.assertEqual([(a.person_id, a.relationship_type) for a in affiliations if a.immediate_pre_oss],
                         [(batch.DOCTOR_ID, "military_assignment")])
        self.assertEqual([a.relationship_type for a in affiliations if a.person_id == batch.DOCTOR_ID],
                         ["student", "unknown", "military_assignment"])
        self.assertTrue({p[1] for p in batch.OPEN}.isdisjoint(a.person_id for a in affiliations))

    def test_unmapped_postwar_and_conflicting_occupations_are_not_assigned(self):
        unassigned = {a[1] for a in batch.ARMY if a[7] is None}
        self.assertEqual(len(unassigned), 3)
        self.assertTrue(unassigned.isdisjoint(a.person_id for a in self.bundle.affiliations))
        school_codes = [a for a in self.bundle.affiliations if a.relationship_type == "student" and not a.organization_key]
        self.assertEqual(len(school_codes), 4)
        self.assertTrue(all(a.claim_confidence == "medium" for a in school_codes))
