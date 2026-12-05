"""Box 611 checks for distinct diplomatic dates, study and Army entry."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1347_box611_closeout import ARMY, CASES, OUT, POMRENZE, PONTON, POOLE


class Box611Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                      for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_every_box_filing_has_its_own_review(self):
        self.assertEqual(set(CASES),set(self.people))
        self.assertEqual(23,len(set(self.people.values())))
        self.assertIn(37246,self.people)
        self.assertNotIn(37323,self.people)
        self.assertEqual(Counter(confirmed=2,high=2,medium=7),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))

    def test_poole_dated_documents_do_not_invent_tenures(self):
        consul,chief = self.roles(POOLE)
        self.assertIn("September 4, 1918",consul.date_precision)
        self.assertIn("December 27, 1921",chief.date_precision)
        for role in (consul,chief):
            self.assertEqual("government_assignment",role.relationship_type)
            self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
            self.assertIsNone(role.start_date)
            self.assertIsNone(role.end_date)

    def test_pomrenze_degree_is_not_an_employer_or_completed_doctorate(self):
        college, = self.roles(POMRENZE)
        self.assertEqual(("University of Chicago","student"),(college.organization_name_as_found,college.relationship_type))
        self.assertIsNone(college.employer_name_status)
        self.assertIn("doctoral completion",college.research_notes)

    def test_army_codes_are_not_employers(self):
        for row in ARMY:
            entry,broad_category = self.roles(row)
            self.assertFalse(entry.immediate_pre_oss)
            self.assertIsNone(broad_category.organization_key)
            self.assertIsNone(broad_category.employer_name_status)
        self.assertEqual("1941-11-12",self.roles(PONTON)[0].start_date)
        self.assertEqual("high",self.roles(PONTON)[0].claim_confidence)
        self.assertIn("does not establish activation",self.roles(37316)[0].research_notes)

    def test_unbridged_candidates_and_conflicts_stay_unattributed(self):
        for row in (37304,37313,37321):
            self.assertEqual([],self.roles(row))
