"""Box 609 regression checks: filing boundaries, coded work and earlier service."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1345_box609_closeout import (
    ARMY, CASES, EARLY_ROWS, OUT, PLEVA, PLOWMAN, PLUNKETT, POE, POESCH,
)


class Box609Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                      for a in cls.bundle.research_attempts}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.people[row]]

    def test_each_review_is_in_the_correct_box(self):
        self.assertEqual(set(CASES),set(self.people))
        self.assertEqual(33,len(set(self.people.values())))
        self.assertNotIn(37136,self.people)  # Plunkett, Box 625; contextual citation only
        self.assertNotIn(37214,self.people)  # Pokora, Box 610
        self.assertEqual(2,len(self.roles(PLUNKETT)))
        self.assertTrue(any(s.key.endswith("plunkett-625") and "M/Sgt" in s.locator
                            for s in self.bundle.sources))

    def test_candidates_and_identifier_conflicts_do_not_inherit_other_biographies(self):
        for row in (PLEVA,PLOWMAN,POE,POESCH,37131,37143):
            self.assertEqual([],self.roles(row))

    def test_only_four_entry_dates_are_verified_pre_oss_affiliations(self):
        self.assertEqual(Counter(high=4,medium=24),
                         Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
        for row in ARMY:
            entry,_ = self.roles(row)
            self.assertEqual(("high","documented_prewar") if row in EARLY_ROWS
                             else ("medium","temporal_relation_uncertain"),
                             (entry.claim_confidence,entry.pre_oss_temporal_basis))
            self.assertFalse(entry.immediate_pre_oss)

    def test_reserve_and_student_data_do_not_create_units_or_employers(self):
        entry,student = self.roles(37140)
        self.assertEqual("1942-11-20",entry.start_date)
        self.assertIn("does not establish activation",entry.research_notes)
        self.assertEqual("student",student.relationship_type)
        self.assertIn("electrical machinery and accessories",self.roles(37213)[1].role_title)
        for row in ARMY:
            _,civilian = self.roles(row)
            self.assertIsNone(civilian.organization_key)
            self.assertIsNone(civilian.employer_name_status)
            self.assertFalse(civilian.last_civilian_pre_service)

    def test_archival_and_conflict_counts_are_explicit(self):
        self.assertEqual(Counter(needs_temporal_review=14,requires_archival_review=12,
                                 needs_identity_review=4,conflicting_sources=3),
                         Counter(p.research_status for p in self.bundle.person_updates))
