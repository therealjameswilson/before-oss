"""Check Box 580 locator coverage, affiliation scope and exact-name safeguards."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1316_box580_closeout import (
    OUT,PACA,PAGA,PAHULES,PAIDAS,PAINTER,PALEDES,PREVIOUS,box_of,
)


class Box580CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={}
        for a in cls.bundle.research_attempts:
            _,page,_,row=a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)]=a

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[k].person_id]

    def test_closes_box_580_with_no_replay_or_merges(self):
        old={k for k in PREVIOUS if 35413<=k<=35446}
        reviewed={k for k in self.attempts if box_of(k)==580}
        self.assertEqual(21,len(reviewed))
        self.assertFalse(reviewed&old)
        self.assertEqual(set(range(35413,35447)),reviewed|old)
        self.assertEqual(30,len(self.attempts))
        self.assertNotEqual(self.attempts[PACA].person_id,self.attempts[PAGA].person_id)
        for r in (35413,35416,35422,35428,PAGA,35520):
            self.assertFalse(self.roles(r))

    def test_civic_membership_does_not_resolve_employment_or_alias(self):
        committee,=self.roles(PACA)
        self.assertEqual(("1940-12","professional_affiliation","publish_qualified"),
                         (committee.start_date,committee.relationship_type,committee.publication_status))
        self.assertIsNone(committee.employer_name_status)

    def test_auxiliary_entry_and_infantry_commission_preserve_prior_categories(self):
        auxiliary,=self.roles(PAINTER)
        self.assertEqual(("1943-05-18","Auxiliary Corps entry","high"),
                         (auxiliary.start_date,auxiliary.role_title,auxiliary.claim_confidence))
        training,=self.roles(PALEDES)
        self.assertEqual(("1942-09","military_assignment","confirmed"),
                         (training.end_date,training.relationship_type,training.claim_confidence))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_earlier_student_status_and_driver_category_are_not_employers(self):
        army,student=self.roles(PAHULES)
        self.assertEqual(("1943-03-03","student"),(army.start_date,student.relationship_type))
        self.assertIsNone(student.organization_key)
        _,driver=self.roles(PAIDAS)
        self.assertIsNone(driver.organization_key)
        self.assertEqual(Counter(confirmed=1,high=2,medium=11),Counter(c.claim_confidence for c in self.bundle.claims))
