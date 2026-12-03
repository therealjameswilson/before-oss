"""Guard the Box 578 and targeted Box 579 outcomes against over-attribution."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1314_boxes578_579_recheck import (
    CASES, COHORT, OLD, OSTHEIMER, OSTHUS, OSTROFF, OTTERSLAND, OURAL,
    OUT, OWYANG, OXHOLM, PFI, PFI_CLAIM, POST_OSS, box_of,
)


class Boxes578And579ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {}
        for a in cls.bundle.research_attempts:
            _,page,_,row=a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)] = a

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[k].person_id]

    def test_reviewed_scope_and_original_cohort(self):
        self.assertEqual(35,len(self.attempts))
        self.assertEqual({35227,35243,35245,35246}|set(range(35301,35319)),
                         {k for k in self.attempts if box_of(k)==578})
        self.assertEqual(COHORT,{k for k,v in CASES.items() if v[2]==OLD})
        self.assertEqual(10,len(COHORT))

    def test_oxholm_corroborates_one_existing_employer_with_earlier_government_roles(self):
        pfi,trade,division = self.roles(OXHOLM)
        self.assertEqual((PFI,"employment","named","high",True),
                         (pfi.key,pfi.relationship_type,pfi.employer_name_status,pfi.claim_confidence,pfi.last_civilian_pre_service))
        self.assertIsNone(pfi.end_date)
        self.assertFalse(pfi.immediate_pre_oss)
        self.assertEqual(("1919","1934-01"),(trade.start_date,division.start_date))
        self.assertTrue(all(a.relationship_type=="government_assignment" for a in (trade,division)))
        claim, = [c for c in self.bundle.claims if c.affiliation_key==PFI]
        self.assertEqual(PFI_CLAIM,claim.key)
        self.assertEqual(2,sum(s.support_type=="supports" for s in claim.sources))

    def test_navy_dates_and_vessel_are_not_civilian_employers(self):
        navy, = self.roles(OSTROFF)
        self.assertEqual(("1942-02","military_assignment","confirmed"),(navy.start_date,navy.relationship_type,navy.claim_confidence))
        self.assertFalse(navy.immediate_pre_oss)
        vessel, = self.roles(OTTERSLAND)
        self.assertEqual(("John P. Pedersen","professional_affiliation","medium"),
                         (vessel.organization_name_as_found,vessel.relationship_type,vessel.claim_confidence))
        self.assertIsNone(vessel.employer_name_status)

    def test_post_oss_dates_conflicts_and_occupation_categories_stay_distinct(self):
        for k in POST_OSS|{OSTHEIMER,OSTHUS,35246,35312,35323,35335}:
            self.assertFalse(self.roles(k))
        student, = self.roles(OURAL)
        self.assertEqual("student",student.relationship_type)
        self.assertIsNone(student.organization_key)
        for k in (35301,35302,35325,35331,35341,35403,35404,OWYANG):
            entry,category = self.roles(k)
            self.assertEqual("military_assignment",entry.relationship_type)
            self.assertEqual("unknown",category.relationship_type)
            self.assertIsNone(category.organization_key)
        self.assertEqual(Counter(confirmed=1,high=7,medium=14),Counter(c.claim_confidence for c in self.bundle.claims))
