"""Verify the Box 579 closeout and Box 580 historical corrections."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1315_box579_closeout import (
    CASES, INTERIOR, INTERIOR_CLAIM, OUT, PADOVER, PAECHTER, PAGE, PACHOWICZ,
    PREVIOUS, box_of,
)


class Box579CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={}
        for a in cls.bundle.research_attempts:
            _,page,_,row=a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)]=a

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[k].person_id]

    def test_full_box_579_closes_without_replaying_previous_profiles(self):
        reviewed={k for k in self.attempts if box_of(k)==579}
        earlier={k for k in PREVIOUS if 35319<=k<=35412}
        expected=set(range(35319,35347))-{35326}|set(range(35401,35413))
        self.assertEqual(26,len(reviewed))
        self.assertFalse(reviewed&earlier)
        self.assertEqual(expected,reviewed|earlier)
        self.assertEqual(CASES.keys(),self.attempts.keys())
        self.assertEqual(39,len(self.attempts))

    def test_padover_interior_role_remains_but_its_sequence_is_corrected(self):
        interior,fcc,california,chicago=self.roles(PADOVER)
        self.assertEqual((INTERIOR,"employment","named","high"),
                         (interior.key,interior.relationship_type,interior.employer_name_status,interior.claim_confidence))
        self.assertFalse(interior.immediate_pre_oss or interior.last_civilian_pre_service)
        fixed,=[c for c in self.bundle.claims if c.affiliation_key==INTERIOR]
        self.assertEqual((INTERIOR_CLAIM,"other_pre_oss_affiliation"),(fixed.key,fixed.claim_type))
        self.assertEqual(("medium","publish_qualified","probable_immediate"),
                         (fcc.claim_confidence,fcc.publication_status,fcc.pre_oss_temporal_basis))
        self.assertTrue(fcc.immediate_pre_oss)
        self.assertFalse(fcc.last_civilian_pre_service)
        self.assertEqual(("1933","1936","professional_affiliation"),
                         (california.start_date,california.end_date,california.relationship_type))
        self.assertEqual(("1932","professional_affiliation"),(chicago.start_date,chicago.relationship_type))

    def test_teaching_membership_and_occupational_categories_are_not_payroll(self):
        lecture,member=self.roles(PAECHTER)
        self.assertEqual(("Lecturer","Member"),(lecture.role_title,member.role_title))
        self.assertTrue(all(a.relationship_type=="professional_affiliation" and a.employer_name_status is None for a in (lecture,member)))
        _,category=self.roles(35433)
        self.assertIn("filling stations and parking lots",category.role_title)
        self.assertIsNone(category.organization_key)
        self.assertEqual("unknown",category.relationship_type)

    def test_page_discrepancies_and_multiple_matching_records_stay_visible(self):
        for k in (PAGE,PACHOWICZ,35441):
            self.assertFalse(self.roles(k))
        self.assertIn("initial is E",self.attempts[PAGE].rejection_reasons)
        self.assertIn("Eloise R. Page",self.attempts[PAGE].rejection_reasons)
        self.assertIn("Two Army rows",self.attempts[PACHOWICZ].rejection_reasons)
        self.assertEqual(Counter(high=7,medium=15),Counter(c.claim_confidence for c in self.bundle.claims))
