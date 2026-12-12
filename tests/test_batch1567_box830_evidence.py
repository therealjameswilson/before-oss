"""Box 830 disposition and timing checks without the private Army source."""
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1567_box830_closeout import OUT, P, ROWS


class Box830EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts = {a.key.removeprefix(P): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}
        cls.affiliations = {a.key: a for a in cls.bundle.affiliations}

    def test_all_filings_return_to_the_queue_with_a_second_attempt(self):
        self.assertEqual(set(self.attempts), {f"p{p}-attempt-{r}" for p,r in ROWS})
        self.assertEqual(len(self.people), 26)
        self.assertEqual({a.attempt_number for a in self.attempts.values()}, {2})
        self.assertTrue(all(a.next_action for a in self.attempts.values()))

    def test_army_categories_do_not_date_work_or_name_an_employer(self):
        for row,slug in ((12,"dick-w-whipple"),(13,"marcel-j-a-whipple")):
            aff = self.affiliations[f"{slug}-army-occupation-row{row}-b1010"]
            self.assertIsNone(aff.organization_key)
            self.assertIsNone(aff.start_date)
            self.assertIsNone(aff.end_date)
            self.assertEqual(aff.pre_oss_temporal_basis, "temporal_relation_uncertain")
            self.assertFalse(aff.last_civilian_pre_service)
            self.assertFalse(aff.immediate_pre_oss)

    def test_whicher_student_class_does_not_date_departure_or_prove_oss_sequence(self):
        student = self.affiliations["theodore-whicher-morningside-student-b1010"]
        coast = self.affiliations["theodore-whicher-coast-artillery-b1010"]
        self.assertIsNone(student.end_date)
        self.assertEqual(student.relationship_type, "student")
        self.assertEqual(coast.relationship_type, "military_assignment")
        self.assertTrue(all(a.pre_oss_temporal_basis == "temporal_relation_uncertain" for a in (student,coast)))

    def test_unlinked_literal_and_archival_leads_remain_unassigned(self):
        for key in ("p499-attempt-44","p499-attempt-45","p500-attempt-7","p500-attempt-14","p500-attempt-16"):
            person = self.people[self.attempts[key].person_id]
            self.assertEqual(person.identity_status, "unresolved")
            self.assertNotIn(person.person_id, {a.person_id for a in self.bundle.affiliations})
        self.assertEqual(len(self.affiliations), 4)


if __name__ == "__main__":
    unittest.main()
