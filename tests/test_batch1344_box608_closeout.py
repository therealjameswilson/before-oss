"""Regression tests for Box 608 chronology, identity and occupation boundaries."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1344_box608_closeout import ARMY, CASES, OUT, PLAUT, PLEASANTS


class Box608Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                      for a in cls.bundle.research_attempts}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_every_filing_has_its_own_review(self):
        self.assertEqual(set(CASES),set(self.people))
        self.assertEqual(28,len(set(self.people.values())))
        self.assertEqual(Counter(confirmed=1,high=5,medium=12),
                         Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))

    def test_plaut_keeps_civilian_employer_and_immediate_naval_assignment_separate(self):
        service, museum = self.roles(PLAUT)
        self.assertEqual("james-plaut-oni-b763",service.key)
        self.assertTrue(service.immediate_pre_oss)
        self.assertEqual("military_assignment",service.relationship_type)
        self.assertIsNone(service.end_date)
        self.assertTrue(museum.last_civilian_pre_service)
        self.assertFalse(museum.immediate_pre_oss)
        self.assertEqual("The Institute of Modern Art, Boston",museum.organization_name_as_found)
        evidence = next(c for c in self.bundle.claims if c.affiliation_key==museum.key)
        self.assertTrue(any(s.source_key.endswith("phillips-plaut") for s in evidence.sources))

    def test_buffalo_is_earlier_than_peabody_and_harvard_education_not_employment(self):
        buffalo, school, peabody = self.roles(PLEASANTS)
        self.assertEqual("Buffalo Museum of Science",buffalo.organization_name_as_found)
        self.assertEqual("named",buffalo.employer_name_status)
        self.assertIn("1938",buffalo.date_precision)
        self.assertFalse(buffalo.immediate_pre_oss or buffalo.last_civilian_pre_service)
        self.assertEqual("student",school.relationship_type)
        self.assertIsNone(school.employer_name_status)
        self.assertTrue(peabody.immediate_pre_oss and peabody.last_civilian_pre_service)

    def test_conflicts_and_active_duty_are_not_inferred(self):
        for row in (37108,37118,37119,37126):
            self.assertEqual([],self.roles(row))
        reserve,student = self.roles(37109)
        self.assertIn("does not establish activation",reserve.research_notes)
        self.assertEqual("student",student.relationship_type)
        self.assertIsNone(student.organization_key)
        self.assertEqual("probable",self.roles(37104)[0].identity_confidence)
        for row in ARMY:
            self.assertTrue(all(a.employer_name_status is None for a in self.roles(row)))
