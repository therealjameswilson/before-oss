"""Guard Box 596 distinctions among schooling, reserve entry and recruitment."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1332_box596_closeout import CASES, MAHLON, OUT, PERLEY


class Box596CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={}
        for attempt in cls.bundle.research_attempts:
            _,page,_,row=attempt.key.split("-")
            cls.people[int(page[1:]),int(row)]=attempt.person_id

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def test_all_filings_updated_independently(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(25,len(set(self.people.values())))
        self.assertEqual(Counter(requires_archival_review=12,needs_temporal_review=10,needs_identity_review=3),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_identical_perkins_names_and_other_comparisons_do_not_transfer_jobs(self):
        self.assertNotEqual(self.people[363,42],self.people[363,43])
        for k in ((363,38),(363,42),(363,43),(364,2),(364,15)):
            self.assertFalse(self.roles(k))

    def test_mahlon_schooling_and_military_service_are_not_employer_claims(self):
        school,army=self.roles(MAHLON)
        self.assertEqual(("Harvard College","student",None,"1940"),
                         (school.organization_name_as_found,school.relationship_type,school.start_date,school.end_date))
        self.assertEqual(("military_assignment","1942-07",False),
                         (army.relationship_type,army.start_date,army.immediate_pre_oss))
        self.assertIsNone(army.city)

    def test_perley_memo_does_not_document_a_transfer(self):
        army,=self.roles(PERLEY)
        self.assertEqual(("military_assignment","medium","temporal_relation_uncertain",False,None),
                         (army.relationship_type,army.claim_confidence,army.pre_oss_temporal_basis,
                          army.immediate_pre_oss,army.start_date))
        identity=next(c for c in self.bundle.claims if c.key=="identity-henry-g-perley-b747")
        self.assertIn("after OSS dissolution",identity.identity_match_assessment)

    def test_reserve_entries_are_distinct_from_active_duty_and_employment(self):
        for k in ((363,39),(364,5)):
            reserve,code=self.roles(k)
            self.assertEqual("Enlisted Reserve Corps entry",reserve.role_title)
            self.assertEqual(("unknown",None,"medium"),
                             (code.relationship_type,code.organization_key,code.claim_confidence))
            self.assertFalse(reserve.immediate_pre_oss)
        self.assertEqual(Counter(high=3,medium=16),Counter(
            c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1332-")))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
