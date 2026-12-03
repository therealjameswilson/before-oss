"""Box 571 safeguards for a split filing, shared references and occupation codes."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1307_box571_recheck import (
    CASES, DARWIN, DAVID, GEORGE, JAMES, JOHN, KARL, NICHOLAS, OUER, OUT, PAUL,
    ROSS, ROY_LEARY, ROY_LERUD,
)


class Box571ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempt={}
        for a in cls.bundle.research_attempts:
            _,pg,_,row=a.key.split("-")
            cls.attempt[int(pg[1:])*100+int(row)]=a
        cls.people={p.person_id:p for p in cls.bundle.person_updates}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempt[k].person_id]

    def test_pages_cohort_and_actual_box_instead_of_neighboring_box(self):
        self.assertEqual(CASES.keys(),self.attempt.keys())
        self.assertEqual(29,len(self.people))
        self.assertEqual(20,sum(x[2]=="no_reliable_result_after_protocol" for x in CASES.values()))
        self.assertNotIn(34909,self.attempt)  # Arthur Oldrey's prior evidence is left intact.
        self.assertTrue(self.people[self.attempt[OUER].person_id].next_action.startswith("Box 571, 230/86/37/07:"))
        self.assertIn("Box 579",self.attempt[OUER].rejection_reasons)

    def test_name_conflicts_are_not_merged_and_have_no_affiliations(self):
        for row in (GEORGE,ROY_LEARY,ROY_LERUD,NICHOLAS,OUER):
            self.assertFalse(self.roles(row))
        self.assertNotEqual(self.attempt[ROY_LEARY].person_id,self.attempt[ROY_LERUD].person_id)
        self.assertEqual("conflicting_sources",self.people[self.attempt[GEORGE].person_id].research_status)
        self.assertIn("George Elliott Olden",self.attempt[GEORGE].rejection_reasons)

    def test_dated_earlier_army_and_civilian_code_are_separate_findings(self):
        for row,day,role in (
            (DARWIN,"1940-10-15","Chauffeurs and drivers"),(ROSS,"1941-08-26","Mechanical treatment of metals"),
        ):
            army,category=self.roles(row)
            self.assertEqual(("military_assignment","documented_prewar","high",day),
                             (army.relationship_type,army.pre_oss_temporal_basis,army.claim_confidence,army.start_date))
            self.assertTrue(category.role_title.startswith(role))
            self.assertIsNone(category.organization_key)
            self.assertIn("amended listing",self.roles(ROSS)[1].role_title)
        for row,label in ((PAUL,"Retail managers"),(JOHN,"Railroad clerks")):
            self.assertTrue(self.roles(row)[1].role_title.startswith(label))
        reserve,student=self.roles(KARL)
        self.assertEqual(("1942-09-21","student",None),(reserve.start_date,student.relationship_type,student.organization_key))
        self.assertEqual(1,len(self.roles(DAVID)))  # No invented interpretation of 993.
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_oliver_adds_qualified_academic_roles_without_overstating_employment(self):
        yale,agora=self.roles(JAMES)
        self.assertEqual(("employment","Yale","1930","1932"),
                         (yale.relationship_type,yale.organization_name_as_found,yale.start_date,yale.end_date))
        self.assertEqual(("professional_affiliation","Agora Excavations","1932","1936"),
                         (agora.relationship_type,agora.organization_name_as_found,agora.start_date,agora.end_date))
        self.assertTrue(all(a.identity_confidence=="probable" and a.claim_confidence=="medium" for a in (yale,agora)))
        self.assertEqual(Counter(medium=11,high=2),Counter(c.claim_confidence for c in self.bundle.claims))
