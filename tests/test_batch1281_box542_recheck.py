import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1281_box542_recheck import CASES, EXACT, MOTOLA, NRC_CLAIM, NRC_ROLE, OUT, P, PLANNED_SLOTS


class Box542RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts = {a.key: a for a in cls.bundle.research_attempts}
        cls.updates = {u.person_id: u for u in cls.bundle.person_updates}

    def test_exact_seventeen_profile_selection_and_alternate_archive_location(self):
        selected = {int(k.rsplit("-", 1)[-1]) for k in self.attempts if k.startswith(P)}
        self.assertEqual(set(CASES) | set(EXACT) | {MOTOLA}, selected)
        self.assertEqual(21, len(self.updates))
        for row in selected:
            a = self.attempts[P + f"attempt-{row}"]
            self.assertEqual(6 if row in PLANNED_SLOTS else 2, a.attempt_number)
            self.assertIn("Box 542", a.next_action)
            self.assertIsNone(self.updates[a.person_id].personnel_file_reviewed)
        self.assertIn("230/86/37/02", self.attempts[P + "attempt-12"].next_action)

    def test_motola_government_and_occupational_context_do_not_create_civilian_employer(self):
        p = self.attempts[P + "attempt-15"].person_id
        army, guard, category = [a for a in self.bundle.affiliations if a.person_id == p]
        self.assertTrue(army.immediate_pre_oss)
        self.assertEqual("1943-08", army.end_date)
        self.assertEqual("military_assignment", army.relationship_type)
        self.assertFalse(army.last_civilian_pre_service)
        self.assertEqual("1939-12-05", guard.start_date)
        self.assertFalse(guard.immediate_pre_oss)
        self.assertEqual("unknown", category.relationship_type)
        self.assertIsNone(category.organization_key)
        for row in EXACT:
            pid = self.attempts[P + f"attempt-{row}"].person_id
            a, = [a for a in self.bundle.affiliations if a.person_id == pid]
            self.assertIsNone(a.organization_key)
            self.assertEqual("publish_qualified", a.publication_status)

    def test_three_employers_are_attributed_to_named_officers_not_namesakes(self):
        for key, employer in (("b1281-p197-attempt-23", "Hearst newspapers"),
                              ("b1281-p337-attempt-31", "U. S. Employment Service"),
                              ("b1281-p444-attempt-23", "Clerk of the Courts of Detroit")):
            pid = self.attempts[key].person_id
            a, = [a for a in self.bundle.affiliations if a.person_id == pid and a.relationship_type == "employment"]
            self.assertEqual(employer, a.organization_name_as_found)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            self.assertEqual("documented_prewar_employer_found", self.updates[pid].research_status)
        self.assertTrue(self.updates[self.attempts["b1281-p197-attempt-23"].person_id].commissioned_officer)

    def test_metraux_revision_preserves_employer_but_not_direct_handoff_or_duplicate(self):
        c, = [c for c in self.bundle.claims if c.key == NRC_CLAIM]
        a, = [a for a in self.bundle.affiliations if a.key == NRC_ROLE]
        self.assertEqual(a.key, c.affiliation_key)
        self.assertEqual("other_pre_oss_affiliation", c.claim_type)
        self.assertEqual("confirmed", a.claim_confidence)
        self.assertEqual("probable_immediate", a.pre_oss_temporal_basis)
        self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        student, = [r for r in self.bundle.affiliations if r.person_id == a.person_id and r.key != NRC_ROLE]
        self.assertEqual("Vassar College", student.organization_name_as_found)
        self.assertEqual("student", student.relationship_type)
        other = self.attempts[P + "attempt-16"].person_id
        self.assertNotEqual(a.person_id, other)
        self.assertNotIn(other, {r.person_id for r in self.bundle.claims})
        self.assertIn("Box 520", self.updates[other].next_action)
