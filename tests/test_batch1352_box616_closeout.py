"""Preserve Box 616 filing and chronology boundaries in the reviewed bundle."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1352_box616_closeout import (
    ARMY, JOBS, JOHN, OUT, POWER, POWER_COMPANY, POYANT, POYNTER,
    PRESS, TIMES, UNCERTAIN, WALTER_E, WALTER_LT,
)


class Box616Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {int(a.key.split("-")[2])*100 + int(a.key.rsplit("-",1)[-1]): a.person_id
                      for a in cls.bundle.research_attempts}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.people[row]]

    def test_scope_and_unsafe_army_candidates(self):
        self.assertEqual({*range(37538,37547),*range(37601,37609)},set(self.people))
        self.assertEqual(17,len(set(self.people.values())))
        for row in (JOHN,WALTER_E,WALTER_LT):
            self.assertEqual([],self.roles(row))
        conflict = next(u for u in self.bundle.person_updates if u.person_id == self.people[WALTER_E])
        self.assertEqual("conflicting_sources",conflict.research_status)

    def test_poynter_keeps_civilian_editor_and_federal_roles_separate(self):
        roles = self.roles(POYNTER)
        self.assertFalse(any(r.immediate_pre_oss for r in roles))
        self.assertEqual([TIMES],[r.key for r in roles if r.last_civilian_pre_service])
        self.assertEqual(2,sum(r.relationship_type == "government_assignment" for r in roles))
        press = next(c for c in self.bundle.claims if c.affiliation_key == PRESS)
        self.assertEqual("other_pre_oss_affiliation",press.claim_type)
        fis = next(r for r in roles if r.organization_name_as_found == "Foreign Information Service")
        self.assertIsNone(fis.start_date)
        self.assertIsNone(fis.end_date)
        claim = next(c for c in self.bundle.claims if c.affiliation_key == fis.key)
        self.assertTrue({"b1352-box616-376-fis-dec","b1352-box616-376-fis-jan"} <= {s.source_key for s in claim.sources})

    def test_poynter_earlier_jobs_are_qualified_and_school_is_not_employment(self):
        roles = self.roles(POYNTER)
        for _,found,*_ in JOBS:
            role = next(r for r in roles if r.organization_name_as_found == found)
            self.assertEqual(("employment","publish_qualified"),(role.relationship_type,role.publication_status))
            self.assertIsNone(role.start_date)
            self.assertIsNone(role.role_title)
        self.assertEqual({("Indiana University","1924"),("Yale University","1927")},
                         {(r.organization_name_as_found,r.end_date) for r in roles if r.relationship_type == "student"})

    def test_power_period_company_name_and_degree_dates(self):
        roles = self.roles(POWER)
        firm = next(r for r in roles if r.key == POWER_COMPANY)
        self.assertEqual("University Microfilms, Inc.",firm.organization_name_as_found)
        self.assertFalse(firm.immediate_pre_oss)
        self.assertEqual("medium",firm.claim_confidence)
        school = next(r for r in roles if r.relationship_type == "student")
        self.assertIn("1927",school.date_precision)
        self.assertIn("1930",school.date_precision)

    def test_post_foundation_army_entries_and_occupation_are_distinct_from_student_history(self):
        for row,(_,day,_,label,_) in ARMY.items():
            entry,occupation,*_ = self.roles(row)
            self.assertEqual((day,UNCERTAIN,"medium"),(entry.start_date,entry.pre_oss_temporal_basis,entry.claim_confidence))
            self.assertFalse(entry.immediate_pre_oss)
            self.assertIn(label,occupation.role_title)
            self.assertIsNone(occupation.organization_key)
        self.assertEqual(("Fairhaven High School","student","1942"),
                         next((r.organization_name_as_found,r.relationship_type,r.end_date)
                              for r in self.roles(POYANT) if r.relationship_type == "student"))
