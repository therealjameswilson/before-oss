"""Guard earlier employment evidence, reserve dates and conflicting IDs."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1329_box593_closeout import CASES, OUT, PECQUET, PEDRICK, PEISS, WALTER


class Box593CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={}
        for attempt in cls.bundle.research_attempts:
            _,page,_,row=attempt.key.split("-")
            cls.people[int(page[1:]),int(row)]=attempt.person_id

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def test_every_filing_gets_its_own_attempt(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(28,len(set(self.people.values())))
        self.assertEqual(Counter(requires_archival_review=10,needs_identity_review=8,needs_temporal_review=7,
                                 completed=2,verified_employer_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_peiss_teaching_is_employment_and_training_is_not(self):
        job,study=self.roles(PEISS)
        self.assertEqual(("Hartford Federal College","employment","named",False,False),
                         (job.organization_name_as_found,job.relationship_type,job.employer_name_status,
                          job.immediate_pre_oss,job.last_civilian_pre_service))
        self.assertEqual(("1934","1937","documented_prewar"),(job.start_date,job.end_date,job.pre_oss_temporal_basis))
        self.assertIn("Approximately",job.date_precision)
        self.assertEqual(("University of Michigan","student",None),
                         (study.organization_name_as_found,study.relationship_type,study.employer_name_status))

    def test_reserve_record_does_not_become_active_duty_or_definite_predecessor(self):
        reserve,code,cadet=self.roles(PEDRICK)
        self.assertEqual(("Enlisted Reserve Corps entry","1942-06-24","temporal_relation_uncertain",False),
                         (reserve.role_title,reserve.start_date,reserve.pre_oss_temporal_basis,reserve.immediate_pre_oss))
        self.assertEqual(("unknown",None),(code.relationship_type,code.organization_name_as_found))
        self.assertEqual(("richard-pedrick-norwich-b743","student",None,None,False),
                         (cadet.key,cadet.relationship_type,cadet.start_date,cadet.end_date,cadet.immediate_pre_oss))
        self.assertIn("Class of 1942",cadet.date_precision)

    def test_shared_or_incompatible_fields_do_not_publish_roles(self):
        for k in ((361,43),(362,1),PECQUET,(362,5),(362,6),(362,17),(362,21),(362,22)):
            self.assertFalse(self.roles(k))
        pecquet=next(u for u in self.bundle.person_updates if u.person_id==self.people[PECQUET])
        self.assertEqual("probable",pecquet.identity_status)
        self.assertIn("differ in length and value",pecquet.identity_evidence)

    def test_walter_army_and_later_order_are_not_conflated(self):
        army,code=self.roles(WALTER)
        self.assertEqual(("1941-07-14","high",False),(army.start_date,army.claim_confidence,army.immediate_pre_oss))
        self.assertIn("Bakery-products",code.role_title)
        self.assertIsNone(code.organization_key)
        self.assertEqual(Counter(high=3,medium=12),Counter(
            c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1329-")))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
